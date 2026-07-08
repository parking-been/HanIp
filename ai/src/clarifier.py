"""
Day 5: 미확인 조건을 대화형으로 되물어서 채워나가는 결정론적 반복문.

resolve_unknowns의 제어 흐름은 고정된 for 루프다 — 어떤 조건을 물어볼지, 언제 멈출지는
전부 코드가 정한다. LLM은 "질문 문장 만들기"와 "답변을 값으로 해석하기" 두 군데에서만
좁게 쓴다 (CLAUDE.md의 "파이프라인, 에이전트 아님" 원칙 유지).
"""

from pathlib import Path
from typing import Any, Optional

from dotenv import load_dotenv
from langchain_openai import ChatOpenAI
from pydantic import BaseModel

from graph_search import STATUS_UNKNOWN, classify_condition

load_dotenv(Path(__file__).resolve().parent.parent / ".env")

LLM_MODEL = "gpt-4o-mini"


def generate_question(condition: dict) -> str:
    answer_type_hint = (
        "예/아니오로 답할 수 있는 질문"
        if condition["operator"] == "eq"
        else "숫자로 답할 수 있는 질문 (금액/크기 등 구체적인 수치를 얼마인지 묻는 형태)"
    )
    llm = ChatOpenAI(model=LLM_MODEL, temperature=0)
    prompt = (
        f"연말정산 세액공제 조건 '{condition['name']}'을 판정하려면 "
        f"'{condition['check_field']}' 값이 필요해. 이 값 하나만 콕 집어서 물어보는 "
        f"자연스러운 한국어 질문을 한 문장만 만들어줘 (조건 전체를 설명하지 말고, "
        f"딱 이 값 하나만 물어볼 것). 영어 변수명을 그대로 노출하지 말고 자연스러운 "
        f"한국어 표현으로 바꿔서 물어봐. 반드시 {answer_type_hint}으로 만들어야 해. "
        "다른 설명 없이 질문 문장만 출력해."
    )
    return llm.invoke(prompt).content.strip()


class _BooleanAnswer(BaseModel):
    value: Optional[bool] = None


class _NumericAnswer(BaseModel):
    value: Optional[float] = None


def parse_answer(condition: dict, question: str, answer_text: str) -> Optional[Any]:
    schema = _BooleanAnswer if condition["operator"] == "eq" else _NumericAnswer

    system_prompt = (
        f"아래 질문에 대한 사용자의 답변에서 값을 추출하세요.\n질문: {question}\n"
        "답변이 긍정(예/네/맞음 등)이면 true, 부정(아니오/아니요/아님 등)이면 false처럼 "
        "명확한 값을 반환하세요. 답변이 정말로 애매하거나 '모르겠다'는 취지이거나, "
        "질문과 무관한 다른 이야기일 때만 value를 null로 반환하세요."
    )

    llm = ChatOpenAI(model=LLM_MODEL, temperature=0)
    structured_llm = llm.with_structured_output(schema)
    result = structured_llm.invoke([("system", system_prompt), ("human", answer_text)])
    return result.value


def resolve_unknowns(conditions: list[dict], profile: dict, ask_fn=input) -> list[dict]:
    resolved = []
    for condition in conditions:
        if condition["status"] != STATUS_UNKNOWN:
            resolved.append(condition)
            continue

        question = generate_question(condition)
        answer_text = ask_fn(f"{question} ")
        value = parse_answer(condition, question, answer_text)

        if value is None:
            print(
                "[안내] 그 답변으로는 확인이 어려워서 이 조건은 나중에 다시 확인이 "
                "필요한 걸로 남겨둘게요."
            )
            resolved.append(condition)
            continue

        profile[condition["check_field"]] = value
        resolved.append(classify_condition(condition, profile))

    return resolved
