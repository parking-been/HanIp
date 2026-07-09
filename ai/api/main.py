"""
Phase 1: 기존 Python Graph RAG 파이프라인(src/)을 REST API로 노출하는 FastAPI 앱.

완전히 무상태(stateless)로 설계 — "지금 몇 번째 미확인 조건을 묻는 중인지" 같은 대화 상태는
이 서비스가 들고 있지 않고, 매 요청마다 필요한 데이터(프로필, 조건)를 전부 받아서 그때그때
계산만 한다. 세션/유저/대화이력 관리는 Phase 2의 Spring이 담당.

실행: uvicorn api.main:app --reload --port 8000
"""

import os
import sys
from pathlib import Path
from typing import Optional

from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from neo4j import GraphDatabase
from pydantic import BaseModel

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

from chat_graph import run_chat_turn  # noqa: E402
from clarifier import generate_question, parse_answer  # noqa: E402
from graph_search import build_benefit_report, classify_condition, traverse_graph  # noqa: E402
from law_retriever import vector_search_law_clauses  # noqa: E402
from recommender import (  # noqa: E402
    RecommendationCard,
    generate_fallback_answer,
    generate_recommendation_card,
)
from tag_extractor import TAG_CATALOG, extract_tags, save_user_tags  # noqa: E402

load_dotenv(Path(__file__).resolve().parent.parent / ".env")

URI = os.environ["NEO4J_URI"]
USER = os.environ["NEO4J_USERNAME"]
PASSWORD = os.environ["NEO4J_PASSWORD"]

app = FastAPI(title="한입 Graph RAG API")

# 개발 단계: Vite 개발 서버(frontend)가 다른 포트(5173)에서 이 API를 직접 호출하므로 CORS 허용.
# TODO(Spring 연동): Spring이 프록시하게 되면 브라우저가 아니라 서버끼리 호출이라 이 설정은
# 불필요해지거나, Spring의 오리진만 허용하도록 좁혀야 함.
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_methods=["*"],
    allow_headers=["*"],
)


# ---------- 스키마 ----------


class RecommendRequest(BaseModel):
    text: str
    profile: dict


class ConditionResult(BaseModel):
    name: str
    check_field: str
    operator: str
    expected: str
    status: str
    reason: Optional[str] = None


class BenefitRecommendation(BaseModel):
    benefit_name: str
    conditions: list[ConditionResult]
    docs: list[str]
    actions: list[str]
    laws: list[str]
    card: RecommendationCard


class RecommendResponse(BaseModel):
    tags: list[str]
    recommendations: list[BenefitRecommendation] = []
    fallback_answer: Optional[str] = None


class ClarifyQuestionRequest(BaseModel):
    condition: ConditionResult


class ClarifyQuestionResponse(BaseModel):
    question: str


class ClarifyAnswerRequest(BaseModel):
    condition: ConditionResult
    question: str
    answer_text: str
    profile: dict


class ClarifyAnswerResponse(BaseModel):
    value: Optional[object] = None
    condition: ConditionResult


class ScanRequest(BaseModel):
    profile: dict


class BenefitCandidate(BaseModel):
    tag_name: str
    benefit_name: str
    summary: str
    benefit_value: str
    status: str  # "신청 가능" | "확인 필요"
    conditions: list[ConditionResult]


class ScanResponse(BaseModel):
    candidates: list[BenefitCandidate]


class PendingCondition(BaseModel):
    condition: ConditionResult
    question: str


class ChatMessageRequest(BaseModel):
    text: Optional[str] = None
    tag_name: Optional[str] = None
    profile: dict
    pending_condition: Optional[PendingCondition] = None
    pending_report: Optional[dict] = None


class ChatMessageResponse(BaseModel):
    reply_type: str
    message: Optional[str] = None
    card: Optional[RecommendationCard] = None
    pending_condition: Optional[PendingCondition] = None
    pending_report: Optional[dict] = None


# ---------- 엔드포인트 ----------


@app.post("/recommend", response_model=RecommendResponse)
def recommend(req: RecommendRequest):
    driver = GraphDatabase.driver(URI, auth=(USER, PASSWORD))
    try:
        with driver.session() as session:
            tags = extract_tags(req.text, req.profile)
            save_user_tags(session, req.profile, tags)

            if not tags:
                law_clauses = vector_search_law_clauses(session, req.text)
                answer = generate_fallback_answer(req.text, law_clauses)
                return RecommendResponse(tags=tags, fallback_answer=answer)

            records = traverse_graph(session, tags)
            recommendations = []
            for record in records:
                report = build_benefit_report(record, req.profile)
                card = generate_recommendation_card(report)
                recommendations.append(
                    BenefitRecommendation(
                        benefit_name=report["benefit"]["name"],
                        conditions=[ConditionResult(**c) for c in report["conditions"]],
                        docs=[d["name"] for d in report["docs"]],
                        actions=[a["name"] for a in report["actions"]],
                        laws=[f"{l['law_name']} {l['article']}" for l in report["laws"]],
                        card=card,
                    )
                )
            return RecommendResponse(tags=tags, recommendations=recommendations)
    except Exception as e:
        raise HTTPException(status_code=502, detail=str(e)) from e
    finally:
        driver.close()


@app.post("/benefits/scan", response_model=ScanResponse)
def benefits_scan(req: ScanRequest):
    """
    자유 텍스트 없이(extract_tags 미사용) 카탈로그의 전체 태그를 순회하며 혜택을 스캔한다.
    조건 중 하나라도 '미충족'이면 그 혜택은 후보에서 제외(필터링). 나머지만 상태를 매겨
    후보로 반환한다 (0~3개, 사용자 프로필에 따라 다름).
    """
    driver = GraphDatabase.driver(URI, auth=(USER, PASSWORD))
    try:
        with driver.session() as session:
            candidates = []
            for tag in TAG_CATALOG:
                tag_name = tag["tag_name"]
                records = traverse_graph(session, [tag_name])
                for record in records:
                    report = build_benefit_report(record, req.profile)
                    statuses = [c["status"] for c in report["conditions"]]

                    if "미충족" in statuses:
                        continue  # 필터링 아웃: 명백히 해당 안 됨

                    status = "확인 필요" if "미확인" in statuses else "신청 가능"
                    candidates.append(
                        BenefitCandidate(
                            tag_name=tag_name,
                            benefit_name=report["benefit"]["name"],
                            summary=report["benefit"].get("summary", ""),
                            benefit_value=report["benefit"].get("benefit_value", ""),
                            status=status,
                            conditions=[ConditionResult(**c) for c in report["conditions"]],
                        )
                    )
            return ScanResponse(candidates=candidates)
    except Exception as e:
        raise HTTPException(status_code=502, detail=str(e)) from e
    finally:
        driver.close()


@app.post("/clarify/question", response_model=ClarifyQuestionResponse)
def clarify_question(req: ClarifyQuestionRequest):
    try:
        question = generate_question(req.condition.model_dump())
        return ClarifyQuestionResponse(question=question)
    except Exception as e:
        raise HTTPException(status_code=502, detail=str(e)) from e


@app.post("/clarify/answer", response_model=ClarifyAnswerResponse)
def clarify_answer(req: ClarifyAnswerRequest):
    try:
        condition = req.condition.model_dump()
        value = parse_answer(condition, req.question, req.answer_text)

        profile = dict(req.profile)
        if value is not None:
            profile[condition["check_field"]] = value
            updated = classify_condition(condition, profile)
        else:
            updated = condition

        return ClarifyAnswerResponse(value=value, condition=ConditionResult(**updated))
    except Exception as e:
        raise HTTPException(status_code=502, detail=str(e)) from e


@app.post("/chat/message", response_model=ChatMessageResponse)
def chat_message(req: ChatMessageRequest):
    """
    plan 11: 혜택 시작(tag_name) / 자유 텍스트(text) / 조건 답변(pending_condition 있음)
    셋 중 하나로 들어와서 LangGraph 그래프를 1회 실행하고 끝난다 (완전 무상태 — 이 응답의
    pending_condition/pending_report를 호출한 쪽이 들고 있다가 다음 요청에 그대로
    돌려줘야 대화가 이어진다).
    """
    driver = GraphDatabase.driver(URI, auth=(USER, PASSWORD))
    try:
        with driver.session() as session:
            pending_condition = (
                {
                    "condition": req.pending_condition.condition.model_dump(),
                    "question": req.pending_condition.question,
                }
                if req.pending_condition
                else None
            )
            final_state = run_chat_turn(
                session,
                text=req.text,
                tag_name=req.tag_name,
                profile=req.profile,
                pending_condition=pending_condition,
                pending_report=req.pending_report,
            )

            next_pending_condition = None
            if final_state.get("pending_condition"):
                pc = final_state["pending_condition"]
                next_pending_condition = PendingCondition(
                    condition=ConditionResult(**pc["condition"]), question=pc["question"]
                )

            return ChatMessageResponse(
                reply_type=final_state["reply_type"],
                message=final_state.get("message"),
                card=final_state.get("card"),
                pending_condition=next_pending_condition,
                pending_report=final_state.get("pending_report"),
            )
    except Exception as e:
        raise HTTPException(status_code=502, detail=str(e)) from e
    finally:
        driver.close()


@app.get("/health")
def health():
    return {"status": "ok"}
