"""
Day 4 파이프라인 ②: 태그에서 시작해 Benefit/Condition/Document/Action/LawClause를
그래프에서 찾고, 각 Condition을 사용자 프로필과 대조해 충족/미충족/미확인 3분류로
판정한다. 이 파일의 main()이 파이프라인 ①(tag_extractor.py)까지 이어붙인 CLI 진입점.

실행 예:
    python src/graph_search.py                # 기본값 "월세 살아"
    python src/graph_search.py "안경 샀어요"
"""

import json
import os
import sys
from pathlib import Path

from dotenv import load_dotenv
from neo4j import GraphDatabase

from tag_extractor import extract_tags, save_user_tags

load_dotenv(Path(__file__).resolve().parent.parent / ".env")

URI = os.environ["NEO4J_URI"]
USER = os.environ["NEO4J_USERNAME"]
PASSWORD = os.environ["NEO4J_PASSWORD"]

PROFILE_PATH = Path(__file__).resolve().parent.parent / "data" / "user_profile.json"

STATUS_MET = "충족"
STATUS_NOT_MET = "미충족"
STATUS_UNKNOWN = "미확인"
STATUS_EMOJI = {STATUS_MET: "✅", STATUS_NOT_MET: "❌", STATUS_UNKNOWN: "⚠️"}


def traverse_graph(session, tags: list[str]) -> list[dict]:
    result = session.run(
        """
        MATCH (t:Tag)-[:SUGGESTS]->(b:Benefit)
        WHERE t.name IN $tags
        OPTIONAL MATCH (b)-[:REQUIRES]->(c:Condition)
        OPTIONAL MATCH (b)-[:NEEDS_DOC]->(d:Document)
        OPTIONAL MATCH (b)-[:NEXT_ACTION]->(a:Action)
        OPTIONAL MATCH (b)-[:BASED_ON]->(l:LawClause)
        RETURN b, collect(DISTINCT c) AS conditions, collect(DISTINCT d) AS docs,
               collect(DISTINCT a) AS actions, collect(DISTINCT l) AS laws
        """,
        tags=tags,
    )
    return [record.data() for record in result]


def _op_eq(value, expected: str) -> bool:
    if isinstance(value, bool):
        return value == (expected.strip().lower() == "true")
    return str(value) == expected


def _op_lte(value, expected: str) -> bool:
    return float(value) <= float(expected)


def _op_gt_pct_of_salary(value, expected: str, profile: dict) -> bool:
    salary = profile.get("salary")
    if not salary:
        raise ValueError("salary 값이 없어 비율을 계산할 수 없습니다")
    return (float(value) / float(salary)) > float(expected)


OPERATORS = {
    "eq": lambda value, expected, profile: _op_eq(value, expected),
    "lte": lambda value, expected, profile: _op_lte(value, expected),
    "gt_pct_of_salary": _op_gt_pct_of_salary,
}


def classify_condition(condition: dict, profile: dict) -> dict:
    field = condition["check_field"]
    if field not in profile or profile[field] is None:
        return {**condition, "status": STATUS_UNKNOWN, "reason": f"'{field}' 값이 프로필에 없습니다"}

    operator = condition["operator"]
    try:
        met = OPERATORS[operator](profile[field], condition["expected"], profile)
    except (KeyError, TypeError, ValueError) as e:
        return {**condition, "status": STATUS_UNKNOWN, "reason": str(e)}

    status = STATUS_MET if met else STATUS_NOT_MET
    return {**condition, "status": status, "reason": None}


def build_benefit_report(record: dict, profile: dict) -> dict:
    return {
        "benefit": record["b"],
        "conditions": [classify_condition(c, profile) for c in record["conditions"]],
        "docs": record["docs"],
        "actions": record["actions"],
        "laws": record["laws"],
    }


def format_report(reports: list[dict]) -> str:
    if not reports:
        return "해당하는 혜택을 찾지 못했습니다 (카탈로그에 없는 상황입니다)."

    blocks = []
    for report in reports:
        benefit = report["benefit"]
        lines = [f"=== {benefit['name']} ===", benefit.get("summary", "")]
        if benefit.get("benefit_value"):
            lines.append(f"혜택: {benefit['benefit_value']}")

        lines.append("\n조건 판정:")
        for c in report["conditions"]:
            emoji = STATUS_EMOJI[c["status"]]
            line = f"  {emoji} {c['name']} ({c['status']})"
            if c["reason"]:
                line += f" — {c['reason']}"
            lines.append(line)

        docs = ", ".join(d["name"] for d in report["docs"]) or "없음"
        actions = ", ".join(a["name"] for a in report["actions"]) or "없음"
        laws = ", ".join(f"{l['law_name']} {l['article']}" for l in report["laws"]) or "없음"
        lines.append(f"\n필요 서류: {docs}")
        lines.append(f"다음 행동: {actions}")
        lines.append(f"법적 근거: {laws}")

        blocks.append("\n".join(lines))

    return "\n\n".join(blocks)


def main():
    text = sys.argv[1] if len(sys.argv) > 1 else "월세 살아"
    profile = json.loads(PROFILE_PATH.read_text(encoding="utf-8"))

    driver = GraphDatabase.driver(URI, auth=(USER, PASSWORD))
    with driver.session() as session:
        tags = extract_tags(text, profile)
        print(f'입력: "{text}" -> 추출된 태그: {tags}\n')
        save_user_tags(session, profile, tags)

        records = traverse_graph(session, tags)
        reports = [build_benefit_report(r, profile) for r in records]
        print(format_report(reports))
    driver.close()


if __name__ == "__main__":
    main()
