# 한입 MVP: Graph RAG 기반 연말정산 혜택 추천 프로토타입

> SSAFY x Kakao 해커톤에서 기획한 '한입' 서비스의 핵심 AI 구조(Graph RAG)를
> 1주 내 실제 동작하는 프로토타입으로 구현하는 실행 계획.

---

## 1. 프로젝트 정의

- **목표**: 사용자 상황 입력 → 그래프 탐색으로 해당 혜택 + 충족/미충족/미확인 조건 판정 → 법령 근거와 함께 추천 카드 생성
- **스코프**: 혜택 시나리오 3개, 데모 사용자 1명(김갓생), Streamlit 채팅 UI
- **명시적 제외**: 마이데이터 연동, 거래패턴 분석, 페르소나 3종, 모바일 UI, 정책 RAG(여유 시 1개만 추가)

### 핵심 포지셔닝 (자소서/면접용)

- 이 시스템은 "검색을 잘하는 시스템"이 아니라 **"판정하고 이유를 설명하는 시스템"**
- 명칭: **Graph RAG 파이프라인** (Agent 아님 — 정해진 순서의 파이프라인이므로)
- 런타임(질문 처리·판정·추천)은 완전 자동, 지식 그래프 구축만 1회 수동 큐레이션

---

## 2. 기술 스택 (확정)

| 역할 | 선택 | 이유 |
|---|---|---|
| 그래프 DB + 벡터 인덱스 | Neo4j Aura Free | 설치 불필요, 그래프+벡터를 한 DB로 (ChromaDB 불필요) |
| LLM 파이프라인 | Python + LangChain (`langchain-neo4j`) | 일직선 파이프라인이므로 LangGraph 불필요 |
| LLM | gpt-4o-mini | 비용 최소 |
| 임베딩 | text-embedding-3-small | 비용 최소 |
| UI | Streamlit | 30줄 채팅 UI |
| 법령 데이터 | 국가법령정보센터 조문 (복붙 허용) | API 자동화는 필수 아님, 선택 과제 |

---

## 3. 그래프 스키마

### 노드 (6종)

| 노드 | 설명 | 주요 속성 |
|---|---|---|
| `User` | 데모 사용자 | name, age, salary, housing_type, owns_house 등 |
| `Tag` | 상황 태그 | name (예: 월세거주자) |
| `Benefit` | 혜택 | name, summary, benefit_value |
| `Condition` | 자격 조건 | name, check_field, operator, expected |
| `Document` | 필요 서류 | name |
| `Action` | 다음 행동 | name |
| `LawClause` | 법령 조문 | law_name, article, text, embedding |

### 관계

```
(User)-[:HAS_TAG]->(Tag)
(Tag)-[:SUGGESTS]->(Benefit)
(Benefit)-[:REQUIRES]->(Condition)
(Benefit)-[:NEEDS_DOC]->(Document)
(Benefit)-[:NEXT_ACTION]->(Action)
(Benefit)-[:BASED_ON]->(LawClause)
```

### Cypher 예시

```cypher
CREATE (b:Benefit {name: "월세 세액공제", summary: "무주택 세대주 월세액의 15~17% 공제"})
CREATE (c:Condition {name: "무주택 세대주", check_field: "owns_house", operator: "eq", expected: "false"})
CREATE (t:Tag {name: "월세거주자"})
CREATE (t)-[:SUGGESTS]->(b)
CREATE (b)-[:REQUIRES]->(c)
```

---

## 4. 시나리오 데이터 (Day 2에 seed.cypher로 입력)

### 시나리오 1: 월세 세액공제 — 근거: 조세특례제한법 제95조의2

| 구분 | 내용 | 사용자 필드 매핑 |
|---|---|---|
| 태그 | #월세거주자 | `housing_type == "월세"` |
| 조건1 | 무주택 세대주 | `owns_house == false` |
| 조건2 | 총급여 8,000만원 이하 | `salary <= 80000000` |
| 조건3 | 국민주택규모(85㎡) 이하 또는 기준시가 4억 이하 | `house_size <= 85` (미확인 가능) |
| 서류 | 임대차계약서, 월세 이체내역, 주민등록등본 | — |
| 행동 | 증빙 등록 후 연말정산 반영 | — |
| 혜택값 | 월세액 15% (총급여 5,500만원 이하 17%), 한도 연 1,000만원 | — |

### 시나리오 2: 의료비 세액공제(안경) — 근거: 소득세법 제59조의4

| 구분 | 내용 | 매핑 |
|---|---|---|
| 태그 | #의료비공제후보 | `expenses`에 안경점 결제 존재 |
| 조건1 | 시력보정용 안경/렌즈 (미용 선글라스 제외) | 사용자 확인 필요 (미확인) |
| 조건2 | 1명당 연 50만원 한도 | `glasses_amount` |
| 조건3 | 총급여 3% 초과 의료비부터 공제 | `salary` 대비 계산 |
| 서류 | 시력교정용 표기 영수증 | — |
| 행동 | 간소화 조회 확인 → 누락 시 직접 등록 | — |

### 시나리오 3: 신용카드 등 소득공제 — 근거: 조세특례제한법 제126조의2

| 구분 | 내용 | 매핑 |
|---|---|---|
| 태그 | #근로소득자 | `income_type == "근로"` |
| 조건1 | 총급여 25% 초과 사용분부터 공제 | `card_usage`, `salary` |
| 공제율 | 신용카드 15%, 체크/현금영수증 30% | — |
| 서류 | 없음 (간소화 자동) | — |
| 행동 | 결제수단 비율 점검 | — |

### 데모 사용자(김갓생) JSON

```json
{
  "name": "김갓생",
  "age": 26,
  "income_type": "근로",
  "salary": 36000000,
  "housing_type": "월세",
  "owns_house": false,
  "monthly_rent": 500000,
  "expenses": [{ "merchant": "OO안경원", "amount": 150000 }]
}
```

### 조건 판정 3분류 (킬러 기능)

Condition 노드의 `check_field`를 사용자 JSON과 대조하여 자동 분류:

- ✅ **충족**: 필드 존재 + 조건 만족
- ❌ **미충족**: 필드 존재 + 조건 불만족
- ⚠️ **미확인**: 필드 없음 → "추가 확인 필요" + 다음 행동 안내

---

## 5. 파이프라인 (4단계)

```
사용자 입력 + 프로필 JSON
  → ① 태그 추출 (LLM structured output)
  → ② 그래프 탐색 (Cypher: 태그→혜택→조건/서류/행동, 조건 3분류 판정)
  → ③ 근거 검색 (BASED_ON 조문 획득 + 자유 질문용 벡터 검색)
  → ④ 답변 생성 (추천 카드: 추천 이유/충족 조건/추가 확인/다음 행동/법적 근거)
```

### ② 그래프 탐색 Cypher 예시

```cypher
MATCH (t:Tag)-[:SUGGESTS]->(b:Benefit)
WHERE t.name IN $tags
OPTIONAL MATCH (b)-[:REQUIRES]->(c:Condition)
OPTIONAL MATCH (b)-[:NEEDS_DOC]->(d:Document)
OPTIONAL MATCH (b)-[:NEXT_ACTION]->(a:Action)
OPTIONAL MATCH (b)-[:BASED_ON]->(l:LawClause)
RETURN b,
       collect(DISTINCT c) AS conditions,
       collect(DISTINCT d) AS docs,
       collect(DISTINCT a) AS actions,
       collect(DISTINCT l) AS laws
```

---

## 6. 7일 일정

| Day | 작업 | 완료 기준 |
|---|---|---|
| 1 | Neo4j Aura 세팅, Cypher 기초(CREATE/MATCH), 리포 구조 잡기 | Browser에서 노드 수동 생성 성공 |
| 2 | 시나리오 3개를 `seed.cypher`로 전부 입력 | 그래프 시각화 스크린샷 확보 |
| 3 | 조문 3개(조특법 95조의2, 126조의2, 소득세법 59조의4) LawClause 노드 + 벡터 인덱스 | 벡터 검색으로 조문 반환 확인 |
| 4 | 파이프라인 ①② 구현 | CLI에서 "월세 살아" → 혜택 + 조건 3분류 출력 |
| 5 | 파이프라인 ③④ 구현 | 추천 카드 완성형 출력 |
| 6 | Streamlit 채팅 UI + 조건 상태 표시 | 데모 시나리오 2개 통과 |
| 7 | README(아키텍처, 설계 판단, 한계와 확장 계획), GitHub 정리 | 리포 공개 |

### 컷라인 규칙

- Day 3 밀리면 → 조문 복붙으로 대체 (법제처 API 포기)
- Day 6 밀리면 → CLI 데모로 마감 (Streamlit 포기)
- **절대 못 버리는 것**: Day 4의 그래프 탐색 + 조건 3분류 (프로젝트의 심장)

---

## 7. 리포 구조 (제안)

```
hanip-graph-rag/
├── README.md
├── PLAN.md                # 이 파일
├── .env.example           # NEO4J_URI, NEO4J_PASSWORD, OPENAI_API_KEY
├── requirements.txt
├── data/
│   ├── seed.cypher        # 지식 그래프 시드 스크립트
│   ├── law_clauses/       # 조문 원문 텍스트 (95조의2.txt 등)
│   └── user_profile.json  # 김갓생 데모 프로필
├── src/
│   ├── graph_setup.py     # 시드 실행 + 벡터 인덱스 생성
│   ├── tag_extractor.py   # ① 태그 추출
│   ├── graph_search.py    # ② 그래프 탐색 + 조건 3분류
│   ├── law_retriever.py   # ③ 근거 검색
│   └── recommender.py     # ④ 답변 생성
└── app.py                 # Streamlit 채팅 UI
```

---

## 8. 설계 판단 기록 (README에도 포함, 면접 대비)

### Q1. 왜 문서 RAG 대신 Graph RAG인가?

문제의 본질이 '검색'이 아니라 **'판정'**이기 때문.

1. **자격 판정은 유사도가 아니라 논리**: "무주택 AND 소득기준 AND 주택규모"의 AND 판정은 벡터 유사도로 불가능. 그래프 순회로만 가능
2. **조건 누락이 구조적으로 불가능**: 문서 RAG의 top-k 청크는 조건 목록의 완전성을 보장 못함. 그래프는 REQUIRES 관계를 전부 순회
3. **설명가능성**: 추천 경로(태그→혜택→조문) 자체가 설명이 됨. 금융 도메인 AI 가이드라인의 신뢰성 원칙과 연결
4. **부족 조건 역추적**: "미확인 조건 → 다음 행동" 계산은 그래프의 차집합 연산. 문서 RAG로는 표현 불가
5. 문서 RAG는 폐기가 아니라 **역할 분담**: 근거 조문 원문 제시·자유 질문 응답에 보조로 사용 (하이브리드)

### Q2. 지식 그래프 수작업 구축은 한계 아닌가?

- 법령은 정확도가 생명 → LLM 자동 추출은 틀린 지식을 자신 있게 답하게 만듦
- 수작업은 결함이 아니라 **정확도를 위한 의도적 선택** (knowledge engineering, 금융/의료/법률 표준)
- 스케일링 전략: LLM으로 조문에서 조건 초안 추출 → 사람 검증(human-in-the-loop) 하이브리드

### Q3. 이건 AI Agent인가?

- 아니다. 정해진 순서의 **파이프라인**. Agent는 LLM이 도구 선택·추가 탐색을 스스로 결정해야 함
- Agent 경험은 SportMate(LangGraph 멀티에이전트)로 별도 보유 → 이 프로젝트는 "단순한 문제엔 단순한 도구" 판단력 어필
- 확장 옵션: 조건 미확인 시 추가 질문/추가 탐색을 LLM이 결정하는 루프 → Agent화 가능

### Q4. Neo4j 말고 PostgreSQL로는 왜 안 되나?

- 가능은 하나 다단계 관계 탐색(태그→혜택→조건→서류→행동)이 재귀 JOIN 지옥이 됨
- 관계 타입별 순회와 경로 반환이 Cypher에서는 한 쿼리

### Q5. 동양생명 직무와의 연결은?

- 보험 보장분석도 "사용자 조건 → 상품/보장 매칭"의 동일 구조
- 세금 도메인을 보험 도메인으로 교체하면 그대로 이식 가능한 아키텍처

---

## 9. 자소서 표현 가이드

- ✅ "해커톤에서 기획한 Graph RAG 아키텍처를 실제 프로토타입으로 구현했습니다"
- ✅ "상담사가 조문을 찾아 자격을 판정하던 과정을 자동화했습니다"
- ❌ "Graph RAG 기반 서비스를 개발/출시했습니다" (과장 금지)
- ❌ "AI Agent를 구축했습니다" (부정확 — 파이프라인임)
