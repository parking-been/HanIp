"""
data/eval_set.jsonl의 12개 케이스로 extract_tags()를 검증한다.
실제 LLM 호출이 들어가는 테스트라 (기존 tag_extractor.run_eval_set()과 동일하게) 비용/시간이
든다 - 순수 로직 테스트(test_graph_search.py)와 분리해둔 이유.
"""

import json
from pathlib import Path

import pytest

from tag_extractor import extract_tags

EVAL_SET_PATH = Path(__file__).resolve().parent.parent / "data" / "eval_set.jsonl"


def load_eval_cases():
    lines = [
        line
        for line in EVAL_SET_PATH.read_text(encoding="utf-8").splitlines()
        if line.strip()
    ]
    return [json.loads(line) for line in lines]


EVAL_CASES = load_eval_cases()


@pytest.mark.parametrize(
    "case", EVAL_CASES, ids=[c["id"] for c in EVAL_CASES]
)
def test_extract_tags_matches_expected(case):
    actual = extract_tags(case["text"], case["profile"])
    assert sorted(actual) == sorted(case["expected_tags"]), (
        f"[{case['category']}] \"{case['text']}\" -> "
        f"expected={case['expected_tags']} actual={actual}"
    )
