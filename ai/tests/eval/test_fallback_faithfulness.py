"""
plan 13 §3 1단계: generate_fallback_answer()의 최소 골든셋 검증.
fb-02(law_clauses가 빈 리스트)는 코드상 결정론적 분기(`if not law_clauses: return ...`)라
LLM 호출이 없다 — 공짜로 검증 가능한 케이스라 우선순위가 높다.
fb-03(질문과 무관한 law_clauses가 검색된 경우)은 "정직하게 모른다고 답하는지" 판단이
필요해서 문자열 체크로 신뢰성 있게 못 잡는다 — eval_set_fallback.jsonl에 tier=
"manual_or_ragas_only"로 남겨두고 이 tier-1 자동 테스트에서는 제외한다.
"""

import json
from pathlib import Path

import pytest

from recommender import generate_fallback_answer

EVAL_SET_PATH = Path(__file__).resolve().parent.parent.parent / "data" / "eval_set_fallback.jsonl"


def _load_cases():
    with open(EVAL_SET_PATH, encoding="utf-8") as f:
        return [json.loads(line) for line in f]


ALL_CASES = _load_cases()
AUTO_CASES = [c for c in ALL_CASES if c["tier"] == "auto"]
AUTO_IDS = [c["id"] for c in AUTO_CASES]


@pytest.mark.parametrize("case", AUTO_CASES, ids=AUTO_IDS)
def test_fallback_answer(case):
    answer = generate_fallback_answer(case["question"], case["law_clauses"])
    checks = case["checks"]

    if checks.get("deterministic"):
        assert answer == checks["expected_answer"], (
            f"{case['id']}: law_clauses가 비어있으면 하드코딩된 안내 메시지가 그대로 "
            f"나와야 함 — 실제: {answer!r}"
        )
        return

    assert answer != checks["must_not_equal"], (
        f"{case['id']}: law_clauses가 있는데 '못 찾음' 메시지가 나옴 — 정상 생성 경로를 "
        f"안 탄 것"
    )
    assert len(answer.strip()) >= checks["min_length"], (
        f"{case['id']}: 답변이 너무 짧음 — {answer!r}"
    )
