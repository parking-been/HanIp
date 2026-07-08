// 한입 지식그래프 시드 데이터 (Day2 + Day3)
// PLAN.md §4 3개 시나리오. LawClause의 text/embedding은 graph_setup.py가
// data/law_clauses/*.txt에서 로드해 채운다 (여기서는 law_name/article만 MERGE).
// 전부 MERGE로 작성 — 재실행해도 중복 노드/관계가 생기지 않는다 (CLAUDE.md 규칙).

// ============================================================
// 시나리오 1: 월세 세액공제 (조세특례제한법 제95조의2)
// ============================================================

MERGE (t1:Tag {name: "월세거주자"})

MERGE (b1:Benefit {name: "월세 세액공제"})
ON CREATE SET
  b1.summary = "무주택 세대주가 지급한 월세액에 대한 세액공제",
  b1.benefit_value = "월세액의 15% (총급여 5,500만원 이하는 17%), 한도 연 1,000만원"

MERGE (t1)-[:SUGGESTS]->(b1)

MERGE (c1_1:Condition {name: "무주택 세대주"})
ON CREATE SET
  c1_1.check_field = "owns_house",
  c1_1.operator = "eq",
  c1_1.expected = "false"
MERGE (b1)-[:REQUIRES]->(c1_1)

MERGE (c1_2:Condition {name: "총급여 8,000만원 이하"})
ON CREATE SET
  c1_2.check_field = "salary",
  c1_2.operator = "lte",
  c1_2.expected = "80000000"
MERGE (b1)-[:REQUIRES]->(c1_2)

MERGE (c1_3:Condition {name: "국민주택규모(85㎡) 이하 또는 기준시가 4억 이하"})
ON CREATE SET
  c1_3.check_field = "house_size",
  c1_3.operator = "lte",
  c1_3.expected = "85"
MERGE (b1)-[:REQUIRES]->(c1_3)

MERGE (d1_1:Document {name: "임대차계약서"})
MERGE (b1)-[:NEEDS_DOC]->(d1_1)
MERGE (d1_2:Document {name: "월세 이체내역"})
MERGE (b1)-[:NEEDS_DOC]->(d1_2)
MERGE (d1_3:Document {name: "주민등록등본"})
MERGE (b1)-[:NEEDS_DOC]->(d1_3)

MERGE (a1:Action {name: "증빙 등록 후 연말정산 반영"})
MERGE (b1)-[:NEXT_ACTION]->(a1)

MERGE (l1:LawClause {law_name: "조세특례제한법", article: "제95조의2"})
MERGE (b1)-[:BASED_ON]->(l1)

// ============================================================
// 시나리오 2: 의료비 세액공제 - 시력보정용 안경/렌즈 (소득세법 제59조의4)
// ============================================================

MERGE (t2:Tag {name: "의료비공제후보"})

MERGE (b2:Benefit {name: "의료비 세액공제(안경)"})
ON CREATE SET
  b2.summary = "시력보정용 안경/렌즈 구입비에 대한 의료비 세액공제",
  b2.benefit_value = "1명당 연 50만원 한도 내 지출액, 총급여 3% 초과분부터 공제 대상"

MERGE (t2)-[:SUGGESTS]->(b2)

MERGE (c2_1:Condition {name: "시력보정용 안경/렌즈 (미용 선글라스 제외)"})
ON CREATE SET
  c2_1.check_field = "vision_correction_purpose",
  c2_1.operator = "eq",
  c2_1.expected = "true"
MERGE (b2)-[:REQUIRES]->(c2_1)

MERGE (c2_2:Condition {name: "1명당 연 50만원 한도"})
ON CREATE SET
  c2_2.check_field = "glasses_amount",
  c2_2.operator = "lte",
  c2_2.expected = "500000"
MERGE (b2)-[:REQUIRES]->(c2_2)

MERGE (c2_3:Condition {name: "총급여 3% 초과 의료비부터 공제"})
ON CREATE SET
  c2_3.check_field = "medical_expense_total",
  c2_3.operator = "gt_pct_of_salary",
  c2_3.expected = "0.03"
MERGE (b2)-[:REQUIRES]->(c2_3)

MERGE (d2:Document {name: "시력교정용 표기 영수증"})
MERGE (b2)-[:NEEDS_DOC]->(d2)

MERGE (a2:Action {name: "간소화 조회 확인 → 누락 시 직접 등록"})
MERGE (b2)-[:NEXT_ACTION]->(a2)

MERGE (l2a:LawClause {law_name: "소득세법", article: "제59조의4"})
MERGE (b2)-[:BASED_ON]->(l2a)
MERGE (l2b:LawClause {law_name: "소득세법 시행령", article: "제118조의5"})
MERGE (b2)-[:BASED_ON]->(l2b)

// ============================================================
// 시나리오 3: 신용카드 등 소득공제 (조세특례제한법 제126조의2)
// ============================================================

MERGE (t3:Tag {name: "근로소득자"})

MERGE (b3:Benefit {name: "신용카드 등 소득공제"})
ON CREATE SET
  b3.summary = "신용카드 등 사용금액 중 총급여 25% 초과분에 대한 소득공제",
  b3.benefit_value = "신용카드 15%, 체크카드/현금영수증 30%"

MERGE (t3)-[:SUGGESTS]->(b3)

MERGE (c3_1:Condition {name: "총급여 25% 초과 사용분부터 공제"})
ON CREATE SET
  c3_1.check_field = "card_usage_total",
  c3_1.operator = "gt_pct_of_salary",
  c3_1.expected = "0.25"
MERGE (b3)-[:REQUIRES]->(c3_1)

// Document 없음 (간소화 자동, PLAN §4 명시)

MERGE (a3:Action {name: "결제수단 비율 점검"})
MERGE (b3)-[:NEXT_ACTION]->(a3)

MERGE (l3:LawClause {law_name: "조세특례제한법", article: "제126조의2"})
MERGE (b3)-[:BASED_ON]->(l3)
