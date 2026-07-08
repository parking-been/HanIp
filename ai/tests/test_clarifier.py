"""
parse_answer()가 예/아니오, 숫자, 애매한 답변, 딴 얘기를 올바르게 구분하는지 검증.
실제 LLM 호출이 들어간다.
"""

import pytest

from clarifier import parse_answer

BOOL_CONDITION = {
    "name": "시력보정용 안경/렌즈 (미용 선글라스 제외)",
    "check_field": "vision_correction_purpose",
    "operator": "eq",
    "expected": "true",
}
BOOL_QUESTION = "시력 보정용 안경이나 렌즈를 구입하셨나요?"

NUMERIC_CONDITION = {
    "name": "국민주택규모(85제곱미터) 이하 또는 기준시가 4억 이하",
    "check_field": "house_size",
    "operator": "lte",
    "expected": "85",
}
NUMERIC_QUESTION = "주택의 면적은 몇 제곱미터인가요?"


@pytest.mark.parametrize(
    "answer_text,expected",
    [
        ("네 시력교정용이었어요", True),
        ("아니요 그냥 패션용이었어요", False),
    ],
)
def test_boolean_answer_parses_clear_yes_no(answer_text, expected):
    result = parse_answer(BOOL_CONDITION, BOOL_QUESTION, answer_text)
    assert result is expected


@pytest.mark.parametrize(
    "answer_text",
    ["잘 모르겠어요", "근데 신용카드는 얼마나 되나요?"],
)
def test_boolean_answer_unclear_or_offtopic_returns_none(answer_text):
    result = parse_answer(BOOL_CONDITION, BOOL_QUESTION, answer_text)
    assert result is None


def test_numeric_answer_parses_value():
    result = parse_answer(NUMERIC_CONDITION, NUMERIC_QUESTION, "한 70제곱미터쯤 돼요")
    assert result == 70.0


@pytest.mark.parametrize(
    "answer_text",
    ["잘 모르겠어요", "그건 왜 물어보세요?"],
)
def test_numeric_answer_unclear_or_offtopic_returns_none(answer_text):
    result = parse_answer(NUMERIC_CONDITION, NUMERIC_QUESTION, answer_text)
    assert result is None
