"""
Day 5 파이프라인 ④: 그래프에서 판정된 사실을 근거로 LLM이 추천 카드(자연어)를 생성한다.
이 파일의 main()이 전체 파이프라인(①②③④ + 대화형 확인)을 이어붙인 최종 CLI 진입점.

실행 예:
    python src/recommender.py                # 기본값 "월세 살아"
    python src/recommender.py "반지하에 삽니다"
"""

import json
import os
import sys
from pathlib import Path

from dotenv import load_dotenv
from langchain_openai import ChatOpenAI
from neo4j import GraphDatabase
from pydantic import BaseModel, Field

from clarifier import resolve_unknowns
from graph_search import build_benefit_report, traverse_graph
from law_retriever import vector_search_law_clauses
from tag_extractor import extract_tags, save_user_tags

load_dotenv(Path(__file__).resolve().parent.parent / ".env")

URI = os.environ["NEO4J_URI"]
USER = os.environ["NEO4J_USERNAME"]
PASSWORD = os.environ["NEO4J_PASSWORD"]

PROFILE_PATH = Path(__file__).resolve().parent.parent / "data" / "user_profile.json"
LLM_MODEL = "gpt-4o-mini"


class RecommendationCard(BaseModel):
    reason: str = Field(description="이 혜택을 추천하는 이유")
    met_summary: str = Field(description="충족된 조건에 대한 설명")
    unresolved_summary: str = Field(description="미충족/미확인 등 추가 확인이 필요한 사항 설명")
    next_action: str = Field(description="사용자가 다음에 해야 할 행동 안내")
    legal_basis: str = Field(description="법적 근거 인용")


def generate_recommendation_card(report: dict) -> RecommendationCard:
    benefit = report["benefit"]
    conditions_text = "\n".join(
        f"- {c['name']}: {c['status']}" + (f" ({c['reason']})" if c.get("reason") else "")
        for c in report["conditions"]
    )
    docs_text = ", ".join(d["name"] for d in report["docs"]) or "없음"
    actions_text = ", ".join(a["name"] for a in report["actions"]) or "없음"
    laws_text = ", ".join(f"{l['law_name']} {l['article']}" for l in report["laws"]) or "없음"

    system_prompt = (
        "당신은 연말정산 세액공제 추천 카드를 작성하는 어시스턴트입니다. 아래 제공된 "
        "조건 판정 결과(충족/미충족/미확인)는 이미 확정된 사실입니다. 절대 판정을 "
        "바꾸거나 다시 판단하지 말고, 이 사실들을 자연스러운 한국어로 설명하는 데에만 "
        "집중하세요."
    )
    human_prompt = (
        f"혜택: {benefit['name']}\n"
        f"설명: {benefit.get('summary', '')}\n"
        f"혜택 내용: {benefit.get('benefit_value', '')}\n\n"
        f"조건 판정 결과:\n{conditions_text}\n\n"
        f"필요 서류: {docs_text}\n"
        f"다음 행동 후보: {actions_text}\n"
        f"법적 근거: {laws_text}"
    )

    llm = ChatOpenAI(model=LLM_MODEL, temperature=0)
    structured_llm = llm.with_structured_output(RecommendationCard)
    return structured_llm.invoke([("system", system_prompt), ("human", human_prompt)])


def format_card(card: RecommendationCard) -> str:
    return (
        f"[추천 이유]\n{card.reason}\n\n"
        f"[충족 조건]\n{card.met_summary}\n\n"
        f"[추가 확인 필요]\n{card.unresolved_summary}\n\n"
        f"[다음 행동]\n{card.next_action}\n\n"
        f"[법적 근거]\n{card.legal_basis}"
    )


def generate_fallback_answer(question: str, law_clauses: list[dict]) -> str:
    if not law_clauses:
        return "관련된 법 조문을 찾지 못했습니다. 다른 방식으로 질문해 주세요."

    clauses_text = "\n\n".join(
        f"[{c['law_name']} {c['article']}]\n{c['text'][:500]}" for c in law_clauses
    )
    system_prompt = (
        "당신은 연말정산 세액공제 안내 어시스턴트입니다. 아래 제공된 법 조문만 근거로 "
        "질문에 짧게 답하세요. 조문에 없는 내용은 추측하지 말고 모른다고 답하세요."
    )
    human_prompt = f"질문: {question}\n\n관련 조문:\n{clauses_text}"

    llm = ChatOpenAI(model=LLM_MODEL, temperature=0)
    return llm.invoke([("system", system_prompt), ("human", human_prompt)]).content


def main():
    text = sys.argv[1] if len(sys.argv) > 1 else "월세 살아"
    profile = json.loads(PROFILE_PATH.read_text(encoding="utf-8"))

    driver = GraphDatabase.driver(URI, auth=(USER, PASSWORD))
    with driver.session() as session:
        tags = extract_tags(text, profile)
        print(f'입력: "{text}" -> 추출된 태그: {tags}\n')
        save_user_tags(session, profile, tags)

        if tags:
            records = traverse_graph(session, tags)
            for record in records:
                report = build_benefit_report(record, profile)
                report["conditions"] = resolve_unknowns(report["conditions"], profile)
                card = generate_recommendation_card(report)
                print("\n" + format_card(card) + "\n")
        else:
            law_clauses = vector_search_law_clauses(session, text)
            print(generate_fallback_answer(text, law_clauses))
    driver.close()


if __name__ == "__main__":
    main()
