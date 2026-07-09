"""
plan 13 §3 1단계: generate_recommendation_card()의 최소 골든셋 검증.
LLM 호출은 하되(구조적 체크만, judge LLM은 안 씀), 판정 자체는 문자열 포함/배제로만
한다 — "가장 흔하고 치명적인 환각 패턴"(엉뚱한 조문 인용)을 가장 싸게 잡는 데 집중.
`met_summary`/`unresolved_summary`가 조건을 정확히 반영하는지 같은 미묘한 검증은
이 tier에서 못 잡는다 (§3 "다음 확장" 참고, ragas Faithfulness로 나중에 보완).
"""

import json
from pathlib import Path

import pytest

from recommender import generate_recommendation_card

EVAL_SET_PATH = Path(__file__).resolve().parent.parent.parent / "data" / "eval_set_cards.jsonl"


def _load_cases():
    with open(EVAL_SET_PATH, encoding="utf-8") as f:
        return [json.loads(line) for line in f]


CASES = _load_cases()
CASE_IDS = [c["id"] for c in CASES]
UNRESOLVED_CASES = [c for c in CASES if c["checks"]["has_unresolved"]]
UNRESOLVED_IDS = [c["id"] for c in UNRESOLVED_CASES]


@pytest.fixture(scope="module")
def cards():
    """케이스당 실제 카드 생성은 한 번만 하고 테스트 함수들이 공유한다 (LLM 호출 비용 절약)."""
    return {case["id"]: generate_recommendation_card(case["report"]) for case in CASES}


@pytest.mark.parametrize("case", CASES, ids=CASE_IDS)
def test_legal_basis_contains_correct_article(case, cards):
    card = cards[case["id"]]
    expected_any = case["checks"]["legal_basis_must_contain_any"]
    assert any(article in card.legal_basis for article in expected_any), (
        f"{case['id']}: legal_basis에 정답 조문({expected_any})이 없음 — {card.legal_basis!r}"
    )


@pytest.mark.parametrize("case", CASES, ids=CASE_IDS)
def test_legal_basis_excludes_other_scenarios(case, cards):
    card = cards[case["id"]]
    forbidden = case["checks"]["legal_basis_must_not_contain_any"]
    leaked = [a for a in forbidden if a in card.legal_basis]
    assert not leaked, (
        f"{case['id']}: legal_basis에 다른 시나리오 조문이 섞임 — {leaked}, "
        f"실제: {card.legal_basis!r}"
    )


@pytest.mark.parametrize("case", UNRESOLVED_CASES, ids=UNRESOLVED_IDS)
def test_unresolved_summary_non_trivial_when_conditions_pending(case, cards):
    """미충족/미확인 조건이 있는데 unresolved_summary가 비거나 무의미하게 짧으면 실패."""
    card = cards[case["id"]]
    assert len(card.unresolved_summary.strip()) >= 10, (
        f"{case['id']}: 미확인/미충족 조건이 있는데 unresolved_summary가 사실상 비어있음 "
        f"— {card.unresolved_summary!r}"
    )
