"""
plan 11의 유일한 에이전트 판단 지점(`interpret_reply`)에 대한 최소 골든셋 검증.
Day4/Day5 교훈 반영 — 이번엔 구현과 같이 만든다(나중에 따로 안 붙임). 실제 LLM 호출이
들어간다.
"""

import json
from pathlib import Path

import pytest

from chat_graph import interpret_reply

EVAL_SET_PATH = (
    Path(__file__).resolve().parent.parent.parent / "data" / "eval_set_interpret_reply.jsonl"
)


def _load_cases():
    with open(EVAL_SET_PATH, encoding="utf-8") as f:
        return [json.loads(line) for line in f]


CASES = _load_cases()


@pytest.mark.parametrize("case", CASES, ids=[c["id"] for c in CASES])
def test_interpret_reply_classifies_correctly(case):
    state = {
        "pending_condition": {"question": case["question"]},
        "text": case["text"],
    }
    result = interpret_reply(state)
    assert result["_reply_kind"] == case["expected_kind"], (
        f"{case['id']} ({case['category']}): 질문={case['question']!r} 답={case['text']!r} "
        f"기대={case['expected_kind']} 실제={result['_reply_kind']}"
    )
