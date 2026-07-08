# 한입 Graph RAG

SSAFY x Kakao 해커톤 기획안('한입')의 핵심 AI 구조에서 출발해, 실서비스로 확장 중.

자세한 배경, 설계 판단은 [`PLAN.md`](./PLAN.md) / [`CLAUDE.md`](./CLAUDE.md) 참고 (아직 프로토타입
단계 기준으로 쓰여있어 일부 내용은 최신화 필요 — `.claude/plan/08-realservice-migration-roadmap.md`가
현재 로드맵의 출처).

## 리포 구조

```
ai/        # Python Graph RAG 파이프라인 (Neo4j + LangChain) + FastAPI 래퍼
backend/   # Spring Boot (인증/유저/대화이력/세션) - 예정
frontend/  # Vue - 예정
```

## 진행 상태

- [x] Neo4j 세팅, 시나리오 3개 시드, 법령 조문 + 벡터 인덱스
- [x] 태그 추출 + 그래프 탐색 + 조건 3분류 파이프라인
- [x] 근거 검색 + LLM 추천 카드 생성 + 대화형 미확인 조건 확인
- [x] 테스트 스위트(pytest) + FastAPI 래퍼(`ai/api`)
- [ ] Spring Boot 백엔드 (인증/유저/대화이력)
- [ ] Vue 프론트엔드
- [ ] Docker Compose 통합 + 배포

## 로컬 실행 (AI 파이프라인)

```bash
cd ai
pip install -r requirements.txt
cp .env.example .env  # 값 채우기
python src/day1_check.py       # Neo4j 연결 테스트
python src/graph_setup.py      # 시드 데이터 + 벡터 인덱스 구축
python src/recommender.py "월세 살아"   # CLI로 전체 파이프라인 실행
pytest tests/                  # 테스트
uvicorn api.main:app --reload  # REST API 서버 (backend/frontend가 호출할 부분)
```
