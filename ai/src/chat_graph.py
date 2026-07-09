"""
Phase 2 (plan 11): 혜택 시작 + 미확인 조건 확인 루프를 LangGraph로 구현.

이 그래프는 요청마다 한 번 실행되고 끝난다 (checkpointer 없음, 완전 무상태) — "다음에
뭘 물어야 하는지"는 이 그래프가 기억하지 않고, 호출한 쪽(Spring, 또는 이 파일의
`run_chat_turn`을 부르는 쪽)이 응답의 `pending_condition`/`pending_report`를 들고 있다가
다음 호출에 그대로 다시 넣어준다.

노드는 딱 하나만 에이전트 판단이다 — `interpret_reply`(🤖, 답변인지 곁다리 질문인지 LLM이
판단). 나머지는 전부 워크플로우: Python 조건 분기이거나, 정해진 자리에서 LLM이 콘텐츠만
생성한다. `PLAN.md` §8 Q3 참고.
"""

from typing import Literal, Optional, TypedDict

from langchain_openai import ChatOpenAI
from langgraph.graph import END, START, StateGraph
from pydantic import BaseModel

from clarifier import generate_question, parse_answer
from graph_search import STATUS_UNKNOWN, build_benefit_report, classify_condition, traverse_graph
from law_retriever import vector_search_law_clauses
from recommender import RecommendationCard, generate_fallback_answer, generate_recommendation_card
from tag_extractor import extract_tags

LLM_MODEL = "gpt-4o-mini"


class ChatState(TypedDict, total=False):
    # 입력 (Spring이 매 요청마다 통째로 넘김)
    text: Optional[str]
    tag_name: Optional[str]
    profile: dict
    pending_condition: Optional[dict]  # {"condition": {...ConditionResult 모양...}, "question": str}
    pending_report: Optional[dict]  # build_benefit_report() 출력 그대로 {benefit, conditions, docs, actions, laws}

    # 출력 — 그래프 실행이 끝난 시점의 pending_condition/pending_report가 곧 "다음" 값이다
    reply_type: str  # "question" | "card" | "clarification" | "text"
    message: Optional[str]
    card: Optional[RecommendationCard]

    # 내부용 (interpret_reply -> route_interpret 전달용, 응답에는 노출 안 함)
    _reply_kind: str


def has_unresolved(report: dict) -> bool:
    """report(dict) 안에 미확인(STATUS_UNKNOWN) 조건이 남았는지만 본다. 노드가 아니라
    순수 Python 조건부 엣지 함수 — LLM 호출 없음."""
    return any(c["status"] == STATUS_UNKNOWN for c in report["conditions"])


# ---------- 세션이 필요 없는 노드 (모듈 최상위 함수 — 단독 테스트하기 쉽다) ----------


class _ReplyKind(BaseModel):
    kind: Literal["answer", "clarification"]


def interpret_reply(state: ChatState) -> dict:
    """🤖 이 그래프의 유일한 에이전트 판단 지점. `pending_condition`이 있을 때만 호출된다
    — 방금 물어본 질문에 사용자가 직접 답했는지, 아니면 용어를 몰라서 되묻는 곁다리
    질문인지 LLM이 판단한다. '모르겠다'류의 답변은 답변으로 취급한다(clarify_answer가
    parse_answer로 넘겨서 None 처리 -> 자연스럽게 재질문으로 이어짐)."""
    question = state["pending_condition"]["question"]
    text = state["text"]

    system_prompt = (
        "사용자가 조건 확인 질문에 답하는 대화 중입니다. 방금 한 질문에 대한 사용자의 "
        "응답을 다음 두 가지 중 하나로 분류하세요.\n"
        "- answer: 질문에 대한 직접적인 답변. 예/아니오, 숫자뿐 아니라 '모르겠어요/"
        "글쎄요/잘 모르겠는데요'처럼 사실 자체를 모른다는 답변도 반드시 answer로 "
        "분류하세요 — 질문은 이해했고 그 사실을 모른다는 뜻이면 answer입니다.\n"
        "- clarification: 질문에 쓰인 용어나 개념 자체를 몰라서 되묻거나("
        "예: '그게 무슨 뜻이에요?'), 질문과 무관한 다른 주제를 물어보는 경우만 "
        "해당합니다.\n"
        "판단이 애매하면 clarification이 아니라 answer로 분류하세요.\n"
        f"방금 한 질문: {question}"
    )
    llm = ChatOpenAI(model=LLM_MODEL, temperature=0)
    structured_llm = llm.with_structured_output(_ReplyKind)
    result = structured_llm.invoke([("system", system_prompt), ("human", text)])
    return {"_reply_kind": result.kind}


def clarify_answer(state: ChatState) -> dict:
    """답변 파싱 + 조건 재판정. 파싱 실패(None)면 pending_report를 안 건드리고 그대로
    반환 — 그 조건이 여전히 미확인이라 has_unresolved가 자연히 같은 조건을 다시 고르고
    ask_question이 같은 질문을 다시 던지게 된다(별도 재요청 분기가 필요 없다)."""
    pending = state["pending_condition"]
    condition, question = pending["condition"], pending["question"]
    value = parse_answer(condition, question, state["text"])

    report = state["pending_report"]
    if value is None:
        return {"pending_report": report}

    profile = dict(state["profile"])
    profile[condition["check_field"]] = value
    updated_condition = classify_condition(condition, profile)

    new_conditions = [
        updated_condition if c["check_field"] == condition["check_field"] else c
        for c in report["conditions"]
    ]
    return {"pending_report": {**report, "conditions": new_conditions}, "profile": profile}


def ask_question(state: ChatState) -> dict:
    """recommend/clarify_answer 공유 노드. 다음 미확인 조건에 대한 질문을 생성하고
    reply_type='question'으로 이번 요청을 끝낸다(다음 요청을 기다림)."""
    report = state["pending_report"]
    condition = next(c for c in report["conditions"] if c["status"] == STATUS_UNKNOWN)
    question = generate_question(condition)
    return {
        "reply_type": "question",
        "message": question,
        "pending_condition": {"condition": condition, "question": question},
        "pending_report": report,
    }


def build_card(state: ChatState) -> dict:
    """recommend/clarify_answer 공유 노드. 미확인 조건이 더 없으면 최종 카드를 만들고
    pending 상태를 비운다(세션 정리는 Spring이 이 응답을 보고 하지만, 그래프 쪽에서도
    다음 상태를 null로 명확히 돌려준다)."""
    report = state["pending_report"]
    card = generate_recommendation_card(report)
    return {
        "reply_type": "card",
        "message": None,
        "card": card,
        "pending_condition": None,
        "pending_report": None,
    }


# ---------- 라우팅 함수 (전부 순수 Python, LLM 호출 없음) ----------


def route_entry(state: ChatState) -> str:
    if state.get("pending_condition"):
        return "interpret_reply"
    if state.get("tag_name"):
        return "build_report_for_tag"
    return "recommend_fresh"


def route_interpret(state: ChatState) -> str:
    return "clarify_answer" if state["_reply_kind"] == "answer" else "explain_term"


def route_unresolved(state: ChatState) -> str:
    report = state.get("pending_report")
    if report is None:
        # recommend_fresh/build_report_for_tag가 이미 fallback 텍스트로 끝낸 경우
        return END
    return "ask_question" if has_unresolved(report) else "build_card"


# ---------- 세션이 필요한 노드 (그래프 빌드 시점에 클로저로 주입) ----------


def build_chat_graph(session):
    def explain_term(state: ChatState) -> dict:
        """곁다리 질문에 대한 설명 생성 + 원래 질문 재첨부. 조건은 그대로 미확인 상태
        유지(pending_condition/pending_report를 안 바꾸고 그대로 돌려줌)."""
        law_clauses = vector_search_law_clauses(session, state["text"])
        explanation = generate_fallback_answer(state["text"], law_clauses)
        original_question = state["pending_condition"]["question"]
        return {
            "reply_type": "clarification",
            "message": f"{explanation}\n\n다시 여쭤볼게요: {original_question}",
            "pending_condition": state["pending_condition"],
            "pending_report": state["pending_report"],
        }

    def build_report_for_tag(state: ChatState) -> dict:
        """카드 클릭(혜택 시작) 진입점. `/benefits/scan`이 이미 조건까지 판정해준
        걸 다시 계산하는 게 아니라, 태그 하나에 대해 traverse_graph+build_benefit_report를
        새로 돌린다 — 스캔 시점과 시작 시점 사이에 프로필이 바뀌었을 수 있어서다."""
        records = traverse_graph(session, [state["tag_name"]])
        if not records:
            return {
                "pending_report": None,
                "reply_type": "text",
                "message": f"'{state['tag_name']}'에 해당하는 혜택을 찾지 못했습니다.",
            }
        report = build_benefit_report(records[0], state["profile"])
        return {"pending_report": report}

    def recommend_fresh(state: ChatState) -> dict:
        """자유 텍스트 진입점. 태그 매칭 안 되면 기존 `/recommend`와 동일하게 법령
        벡터검색 폴백으로 빠진다. 여러 태그/혜택이 매칭돼도 첫 번째 것만 다룬다 —
        여러 혜택을 동시에 판단하는 건 plan 12의 2단계(다중 혜택 의도분석, 진짜
        에이전트가 필요한 자리)의 몫이라 이번 범위 밖이다."""
        tags = extract_tags(state["text"], state["profile"])
        if not tags:
            law_clauses = vector_search_law_clauses(session, state["text"])
            answer = generate_fallback_answer(state["text"], law_clauses)
            return {"pending_report": None, "reply_type": "text", "message": answer}

        records = traverse_graph(session, tags)
        if not records:
            return {
                "pending_report": None,
                "reply_type": "text",
                "message": "해당하는 혜택을 찾지 못했습니다.",
            }
        report = build_benefit_report(records[0], state["profile"])
        return {"pending_report": report}

    graph = StateGraph(ChatState)
    graph.add_node("interpret_reply", interpret_reply)
    graph.add_node("clarify_answer", clarify_answer)
    graph.add_node("explain_term", explain_term)
    graph.add_node("build_report_for_tag", build_report_for_tag)
    graph.add_node("recommend_fresh", recommend_fresh)
    graph.add_node("ask_question", ask_question)
    graph.add_node("build_card", build_card)

    graph.add_conditional_edges(
        START,
        route_entry,
        {
            "interpret_reply": "interpret_reply",
            "build_report_for_tag": "build_report_for_tag",
            "recommend_fresh": "recommend_fresh",
        },
    )
    graph.add_conditional_edges(
        "interpret_reply",
        route_interpret,
        {"clarify_answer": "clarify_answer", "explain_term": "explain_term"},
    )
    for source in ("clarify_answer", "build_report_for_tag", "recommend_fresh"):
        graph.add_conditional_edges(
            source,
            route_unresolved,
            {"ask_question": "ask_question", "build_card": "build_card", END: END},
        )

    graph.add_edge("explain_term", END)
    graph.add_edge("ask_question", END)
    graph.add_edge("build_card", END)

    return graph.compile()


def run_chat_turn(
    session,
    *,
    text: Optional[str] = None,
    tag_name: Optional[str] = None,
    profile: dict,
    pending_condition: Optional[dict] = None,
    pending_report: Optional[dict] = None,
) -> dict:
    """그래프를 1회 빌드 + 1회 실행하고 최종 state를 반환한다. 요청마다 새로 부른다
    (checkpointer 없음 — 무상태 원칙, `PLAN.md` §8 Q3 / plan 11 참고)."""
    graph = build_chat_graph(session)
    initial_state: ChatState = {
        "text": text,
        "tag_name": tag_name,
        "profile": profile,
        "pending_condition": pending_condition,
        "pending_report": pending_report,
    }
    return graph.invoke(initial_state)


def main():
    """수동 확인용: 태그로 혜택 하나를 시작해서 그래프가 뭘 돌려주는지 눈으로 본다."""
    import json
    import os
    from pathlib import Path

    from dotenv import load_dotenv
    from neo4j import GraphDatabase

    load_dotenv(Path(__file__).resolve().parent.parent / ".env")
    profile_path = Path(__file__).resolve().parent.parent / "data" / "user_profile.json"
    profile = json.loads(profile_path.read_text(encoding="utf-8"))

    driver = GraphDatabase.driver(
        os.environ["NEO4J_URI"], auth=(os.environ["NEO4J_USERNAME"], os.environ["NEO4J_PASSWORD"])
    )
    with driver.session() as session:
        state = run_chat_turn(session, tag_name="월세거주자", profile=profile)
        print(f"reply_type={state['reply_type']}")
        print(f"message={state.get('message')}")
        print(f"pending_condition={state.get('pending_condition')}")
    driver.close()


if __name__ == "__main__":
    main()
