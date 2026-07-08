"""
classify_condition()의 eq/lte/gt_pct_of_salary 연산자 단위 테스트.
LLM/Neo4j 호출 없이 순수 로직만 테스트한다 (제일 싸고 빠르게 돌릴 수 있는 테스트).
"""

import pytest

from graph_search import STATUS_MET, STATUS_NOT_MET, STATUS_UNKNOWN, classify_condition


def make_condition(check_field, operator, expected, name="테스트 조건"):
    return {"name": name, "check_field": check_field, "operator": operator, "expected": expected}


class TestEqOperator:
    def test_bool_field_matches_expected_true(self):
        condition = make_condition("vision_correction_purpose", "eq", "true")
        result = classify_condition(condition, {"vision_correction_purpose": True})
        assert result["status"] == STATUS_MET

    def test_bool_field_matches_expected_false(self):
        condition = make_condition("owns_house", "eq", "false")
        result = classify_condition(condition, {"owns_house": False})
        assert result["status"] == STATUS_MET

    def test_bool_field_mismatch(self):
        condition = make_condition("owns_house", "eq", "false")
        result = classify_condition(condition, {"owns_house": True})
        assert result["status"] == STATUS_NOT_MET

    def test_field_missing_is_unknown(self):
        condition = make_condition("vision_correction_purpose", "eq", "true")
        result = classify_condition(condition, {})
        assert result["status"] == STATUS_UNKNOWN
        assert "값이 프로필에 없습니다" in result["reason"]

    def test_field_none_is_unknown(self):
        condition = make_condition("vision_correction_purpose", "eq", "true")
        result = classify_condition(condition, {"vision_correction_purpose": None})
        assert result["status"] == STATUS_UNKNOWN


class TestLteOperator:
    def test_value_within_limit(self):
        condition = make_condition("salary", "lte", "80000000")
        result = classify_condition(condition, {"salary": 36000000})
        assert result["status"] == STATUS_MET

    def test_value_equals_limit(self):
        condition = make_condition("house_size", "lte", "85")
        result = classify_condition(condition, {"house_size": 85})
        assert result["status"] == STATUS_MET

    def test_value_exceeds_limit(self):
        condition = make_condition("house_size", "lte", "85")
        result = classify_condition(condition, {"house_size": 90})
        assert result["status"] == STATUS_NOT_MET

    def test_field_missing_is_unknown(self):
        condition = make_condition("house_size", "lte", "85")
        result = classify_condition(condition, {"salary": 36000000})
        assert result["status"] == STATUS_UNKNOWN

    def test_non_numeric_value_is_unknown_not_crash(self):
        condition = make_condition("house_size", "lte", "85")
        result = classify_condition(condition, {"house_size": "모름"})
        assert result["status"] == STATUS_UNKNOWN


class TestGtPctOfSalaryOperator:
    def test_expense_exceeds_percentage(self):
        condition = make_condition("medical_expense_total", "gt_pct_of_salary", "0.03")
        profile = {"salary": 36000000, "medical_expense_total": 2000000}
        result = classify_condition(condition, profile)
        assert result["status"] == STATUS_MET

    def test_expense_below_percentage(self):
        condition = make_condition("medical_expense_total", "gt_pct_of_salary", "0.03")
        profile = {"salary": 36000000, "medical_expense_total": 500000}
        result = classify_condition(condition, profile)
        assert result["status"] == STATUS_NOT_MET

    def test_check_field_missing_is_unknown(self):
        condition = make_condition("card_usage_total", "gt_pct_of_salary", "0.25")
        result = classify_condition(condition, {"salary": 36000000})
        assert result["status"] == STATUS_UNKNOWN

    def test_salary_missing_is_unknown_not_crash(self):
        condition = make_condition("card_usage_total", "gt_pct_of_salary", "0.25")
        profile = {"card_usage_total": 10000000}
        result = classify_condition(condition, profile)
        assert result["status"] == STATUS_UNKNOWN

    def test_salary_zero_is_unknown_not_crash(self):
        condition = make_condition("card_usage_total", "gt_pct_of_salary", "0.25")
        profile = {"salary": 0, "card_usage_total": 10000000}
        result = classify_condition(condition, profile)
        assert result["status"] == STATUS_UNKNOWN


def test_unknown_operator_is_unknown_not_crash():
    condition = make_condition("salary", "gte", "1000")
    result = classify_condition(condition, {"salary": 2000})
    assert result["status"] == STATUS_UNKNOWN
