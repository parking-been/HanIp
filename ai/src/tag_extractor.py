"""
Day 4 파이프라인 ①: 자유 텍스트 + 사용자 프로필을 보고 고정 Tag 카탈로그 중
해당하는 태그를 골라 (User)-[:HAS_TAG]->(Tag)로 그래프에 반영한다.

Tag는 절대 새로 만들지 않는다 (CLAUDE.md 규칙) — MATCH로만 조회하고, 카탈로그
밖 태그가 나오면 경고만 출력하고 건너뛴다.
"""

import json
import logging
from pathlib import Path
from typing import List, Literal

from dotenv import load_dotenv
from langchain_openai import ChatOpenAI
from pydantic import Field, create_model

load_dotenv(Path(__file__).resolve().parent.parent / ".env")

logger = logging.getLogger(__name__)

LLM_MODEL = "gpt-4o-mini"
EVAL_SET_PATH = Path(__file__).resolve().parent.parent / "data" / "eval_set.jsonl"

# NOTE: data/seed.cypher의 Tag/Benefit과 반드시 동기화 유지
TAG_CATALOG = [
    {
        "tag_name": "월세거주자",
        "benefit_summary": (
            "무주택 세대주가 매달 내는 월세액에 대한 세액공제. 매달 내는 임차료(월세)를 "
            "언급하는 경우에만 해당하며, 전세(보증금 중심 계약)는 해당하지 않음"
        ),
    },
    {
        "tag_name": "의료비공제후보",
        "benefit_summary": (
            "시력보정용 안경/렌즈 등 의료비 지출에 대한 세액공제. 안경, 렌즈, 병원비 등 "
            "의료비 지출을 언급하는 경우에 해당"
        ),
    },
    {
        "tag_name": "근로소득자",
        "benefit_summary": (
            "회사에 다니는 등 근로소득이 있는 사람의 신용카드 등 사용금액에 대한 소득공제. "
            "회사/직장에 다닌다는 언급이나 신용카드·체크카드 사용을 언급하는 경우에 해당"
        ),
    },
]


def build_tag_schema(tag_names: list[str]):
    return create_model(
        "TagExtraction",
        tags=(
            List[Literal[tuple(tag_names)]],
            Field(
                default_factory=list,
                description=(
                    "사용자 상황에 명확히 해당하는 태그만 선택. 카탈로그에 없는 "
                    "상황이면 빈 리스트를 반환하고 새 태그를 만들지 말 것."
                ),
            ),
        ),
    )


def extract_tags(user_input: str, profile: dict) -> list[str]:
    tag_names = [t["tag_name"] for t in TAG_CATALOG]
    schema = build_tag_schema(tag_names)

    catalog_text = "\n".join(
        f"- {t['tag_name']}: {t['benefit_summary']}" for t in TAG_CATALOG
    )
    system_prompt = (
        "당신은 연말정산 세액공제 태그 분류기입니다. 아래 태그 목록 중, "
        "사용자 입력 문장이 실제로 언급하거나 암시하는 상황에 해당하는 것만 "
        "고르세요.\n\n태그 목록:\n{catalog}\n\n"
        "판단 기준:\n"
        "- 입력 문장이 어떤 주제(월세/의료비/신용카드 등)를 말하는지가 우선 기준입니다.\n"
        "- 사용자 프로필은 그 주제와 관련해 실제로 조건에 부합하는지 보조로 "
        "확인할 때만 참고하세요. 입력 문장과 무관한 프로필 사실(예: 안경 얘기를 "
        "하는데 근로소득자라는 이유만으로 근로소득자 태그를 고르는 것)은 "
        "고르지 마세요.\n"
        "- 목록에 없는 상황이면 빈 리스트를 반환하세요. 목록에 없는 새 태그를 "
        "만들지 마세요."
    ).format(catalog=catalog_text)
    human_prompt = (
        f"사용자 입력: {user_input}\n"
        f"사용자 프로필: {json.dumps(profile, ensure_ascii=False)}"
    )

    llm = ChatOpenAI(model=LLM_MODEL, temperature=0)
    structured_llm = llm.with_structured_output(schema)
    result = structured_llm.invoke(
        [("system", system_prompt), ("human", human_prompt)]
    )

    validated = [t for t in result.tags if t in tag_names]
    if len(validated) != len(result.tags):
        dropped = set(result.tags) - set(validated)
        logger.warning("카탈로그 밖 태그 감지 및 제외: %s", dropped)
    return validated


def save_user_tags(session, profile: dict, tags: list[str]) -> None:
    name = profile["name"]
    scalar_profile = {k: v for k, v in profile.items() if k != "expenses"}

    session.execute_write(
        lambda tx: tx.run(
            "MERGE (u:User {name: $name}) SET u += $scalar_profile",
            name=name,
            scalar_profile=scalar_profile,
        ).consume()
    )

    for tag in tags:
        result = session.execute_write(
            lambda tx: tx.run(
                """
                MATCH (t:Tag {name: $tag_name})
                MATCH (u:User {name: $user_name})
                MERGE (u)-[:HAS_TAG]->(t)
                RETURN t.name AS matched
                """,
                tag_name=tag,
                user_name=name,
            ).data()
        )
        if not result:
            logger.warning("태그 '%s'가 카탈로그에 없어 User에 연결하지 못했습니다.", tag)


def run_eval_set(eval_path: Path) -> None:
    lines = [
        line for line in eval_path.read_text(encoding="utf-8").splitlines() if line.strip()
    ]
    total = 0
    passed = 0
    for line in lines:
        case = json.loads(line)
        actual = extract_tags(case["text"], case["profile"])
        expected = case["expected_tags"]
        ok = sorted(actual) == sorted(expected)
        total += 1
        passed += int(ok)
        status = "PASS" if ok else "FAIL"
        print(
            f"[{status}] {case['id']} ({case['category']}) "
            f"expected={expected} actual={actual}"
        )
    print(f"\n총 {total}건 중 {passed}건 통과 ({passed / total:.0%})")


def main():
    logging.basicConfig(level=logging.INFO)
    print(f"태그 카탈로그: {[t['tag_name'] for t in TAG_CATALOG]}\n")
    run_eval_set(EVAL_SET_PATH)


if __name__ == "__main__":
    main()
