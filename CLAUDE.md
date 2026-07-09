# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project overview

Prototype implementation of "한입" (Hanip), a Graph RAG pipeline that recommends year-end tax
settlement (연말정산) benefits. Given a user profile (JSON) and a free-text query, it walks a
Neo4j knowledge graph to determine which benefits apply and classifies each eligibility condition
as met / not-met / unknown, then generates a recommendation card citing the relevant law clause.

This started as an explicit **pipeline, not an agent** during the 7-day hackathon build. The
deterministic stages — graph traversal, 3-way condition classification (met/not-met/unknown) —
stay a fixed-order pipeline permanently, since tax/legal correctness requires these to run every
time, never skipped by LLM discretion. The currently-designed conversational layer
(`.claude/plan/11`) is a **workflow with an LLM judgment node**, not an agent: a node
(`interpret_reply`) uses an LLM to classify an ambiguous reply into one of two fixed branches
(direct answer vs. a tangential question like "what does 인적공제 mean?"), but that's a
classifier wired into fixed edges, not a tool-calling loop with any real autonomy — don't call it
"agentic" in docs or interviews. A genuine tool-calling agent (LangGraph, real autonomy over which
tools to call and in what order) is planned for a different, not-yet-designed spot — the
multi-benefit intent-analysis step from the original hackathon deck (p.26 step 2, "AI 분석
에이전트") — because that decision space is actually open-ended, unlike the two-way
`interpret_reply` classification. See `PLAN.md` §8 Q3 for the full rationale (why Graph RAG over
document RAG, why Neo4j over Postgres, where the real agent boundary is and isn't) — read it
before making architectural changes, since several
choices here are deliberate hackathon/interview talking points, not oversights.

The project follows a 7-day build plan (see `PLAN.md` §6); check `README.md`'s checklist to see
which days are actually done before assuming a component exists.

## Commands

```bash
pip install -r requirements.txt
cp .env.example .env        # fill in NEO4J_URI, NEO4J_USERNAME, NEO4J_PASSWORD, OPENAI_API_KEY
python src/day1_check.py    # sanity-checks Neo4j connectivity (CREATE/MATCH/DELETE round-trip)
```

There is no test suite, linter, or build step configured yet. Streamlit UI (`app.py`) and the
pipeline modules under `src/` are planned but largely not yet implemented as of this writing —
verify a file exists before editing it rather than assuming the Day 7 layout in `PLAN.md` §7 is
already in place.

Required env vars (from `.env.example`): `NEO4J_URI`, `NEO4J_USERNAME`, `NEO4J_PASSWORD`,
`OPENAI_API_KEY`. Neo4j is Aura (managed, free tier) — no local DB to run.

## Architecture

### Graph schema

7 node types: `User`, `Tag`, `Benefit`, `Condition`, `Document`, `Action`, `LawClause`
(the last with a vector-embedded `text` field for semantic search over statute text).

Relationships:
```
(User)-[:HAS_TAG]->(Tag)
(Tag)-[:SUGGESTS]->(Benefit)
(Benefit)-[:REQUIRES]->(Condition)
(Benefit)-[:NEEDS_DOC]->(Document)
(Benefit)-[:NEXT_ACTION]->(Action)
(Benefit)-[:BASED_ON]->(LawClause)
```

**Static vs. dynamic — this distinction is load-bearing, not cosmetic:**

| | Static (curated once, via `data/seed.cypher`) | Dynamic (created per request) |
|---|---|---|
| Nodes | `Tag`, `Benefit`, `Condition`, `Document`, `Action`, `LawClause` | `User` |
| Relationships | `SUGGESTS`, `REQUIRES`, `NEEDS_DOC`, `NEXT_ACTION`, `BASED_ON` | `HAS_TAG` |

`Tag` is a **fixed vocabulary**, not free-form LLM output — names like "월세거주자" or
"의료비공제후보" are seeded up front specifically so their `SUGGESTS→Benefit` edges already
exist. The only thing created at query time is a `User` node and a `HAS_TAG` edge connecting it
to an *existing* `Tag`. Tag extraction (stage 1 below) must `MATCH` the Tag by name, never
`CREATE` it — creating a fresh `Tag{name:"월세거주자"}` node per request produces an orphan with
no `SUGGESTS` edge, and graph traversal silently returns nothing for it. Use `MERGE` for the
`HAS_TAG` edge (idempotent) and plain `MATCH` (not `MERGE`) to look up the Tag itself — if the
LLM extracts a tag name that isn't in the catalog, that's a bug/unhandled case to surface, not a
new node to create.

The knowledge graph (tags, benefits, conditions, docs, actions, law clauses, and the edges between
them) is curated by hand via `data/seed.cypher`, not LLM-extracted — accuracy matters more than
scale for legal/eligibility content here (see `PLAN.md` §8 Q2). Only `User` + `HAS_TAG` are
produced by the runtime pipeline.

### Pipeline (4 stages, run in order)

1. **Tag extraction** (`src/tag_extractor.py`) — LLM structured output matches free text + user
   profile against the fixed `Tag` catalog (e.g. "월세거주자"), then `MATCH`es the existing `Tag`
   node and `MERGE`s a `HAS_TAG` edge from the `User`. It does not create new `Tag` nodes.
2. **Graph traversal** (`src/graph_search.py`) — Cypher walk from matched `Tag`s through
   `SUGGESTS`→`Benefit`, then `OPTIONAL MATCH` out to `Condition`/`Document`/`Action`/`LawClause`.
   Each `Condition.check_field` is diffed against the user's profile JSON to classify it as
   충족 (met) / 미충족 (not met) / 미확인 (unknown — field absent from profile). This 3-way
   classification is the core feature of the whole project; don't simplify it away.
3. **Evidence retrieval** (`src/law_retriever.py`) — resolves `BASED_ON` law clauses for citation,
   plus vector search over `LawClause.embedding` for open-ended follow-up questions.
4. **Answer generation** (`src/recommender.py`) — assembles a recommendation card: reason,
   met conditions, unresolved conditions, next action, legal citation.

`src/graph_setup.py` is the one-time setup script: runs `data/seed.cypher` and builds the vector
index on `LawClause`.

### Data layout

- `data/seed.cypher` — hand-written seed script for the 3 demo benefit scenarios (월세 세액공제,
  의료비 세액공제, 신용카드 소득공제— full details with `check_field`/`operator`/`expected`
  mappings are in `PLAN.md` §4).
- `data/law_clauses/` — raw statute text per clause (e.g. `95조의2.txt`).
- `data/user_profile.json` — the single demo user (김갓생) used for all scenario testing.

### Why this shape (don't undo without reading PLAN.md §8)

- Eligibility is an AND of conditions across a graph path — vector similarity can't do logical
  AND, so plain document RAG can't replace the graph traversal.
- The traversal path itself (tag → benefit → clause) *is* the explanation, which is why answers
  can cite exact reasoning instead of paraphrasing retrieved chunks.
- Document RAG isn't discarded — it's the fallback for open-ended questions beyond the 3 seeded
  scenarios, via the `LawClause` vector index.

## Git 브랜치 전략

### 브랜치 명명

사람이 만들든 에이전트가 만들든 브랜치 이름은 **하나의 형식으로 통일**한다 —
누가 만들었는지는 구분하지 않는다 (커밋도 항상 사용자 이름으로만 남기 때문에,
이 프로젝트에서는 애초에 git 어디에도 에이전트/사람 작업을 구분하는 흔적을
남기지 않기로 확정함).

| 브랜치 종류 | 패턴 | 예시 |
|---|---|---|
| 기능 브랜치 (PR 대상, 유일하게 main에 머지됨) | `{type}/{이슈번호}-{설명}` (type: feature\|fix\|chore\|docs\|refactor) | `feature/42-benefit-api` |
| 병렬 작업용 임시 브랜치 (worktree 격리 중에만 존재, PR 안 나감) | `{type}/{이슈번호}-{설명}-{역할}` (역할: be\|fe\|ai) | `feature/42-benefit-api-be` |

병렬 작업용 임시 브랜치가 필요한 이유는 사람/에이전트 구분이 아니라 **git
제약** 때문이다 — 같은 브랜치를 두 worktree가 동시에 체크아웃할 수 없어서,
병렬로 도는 동안만 서로 다른 이름이 필요하다. 작업이 끝나면 기능 브랜치로
합치고 임시 브랜치는 삭제한다.

### 병렬 작업 규칙

- `backend-developer`/`frontend-developer`/`ai-developer`는 각자 `backend/`,
  `frontend/`, `ai/` 디렉터리 밖을 수정하지 않는다 (서브에이전트 정의에 이미 강제됨).
  담당 디렉터리가 겹치지 않으므로 병합 충돌은 구조적으로 거의 없다.
- 이 세 에이전트를 병렬로 스폰할 때는 반드시 `isolation: "worktree"`를 사용하고,
  각자 위 표의 "병렬 작업용 임시 브랜치"(`{type}/{이슈번호}-{설명}-{역할}`)에서
  작업한다 — 병합 충돌 방지가 아니라, 같은 워킹 디렉터리에서 동시에
  `git checkout`/빌드를 돌릴 때 생기는 레이스를 막기 위함.
- 병렬 작업이 끝나면 각 임시 브랜치를 기능 브랜치(`{type}/{이슈번호}-{설명}`)로
  합치고, 임시 브랜치는 삭제한다. PR은 기능 브랜치 하나로만 연다.
- `planner`/`qa-reviewer`는 읽기 전용이라 worktree 불필요.
- 담당 경계가 애매한 작업(여러 디렉터리에 걸침)은 병렬화하지 말고 순차 실행한다.

### main 브랜치 보호

- 직접 push 금지 (사람 포함), PR 필수
- 변경 경로별 필수 status check: `backend/**`→`gradlew build test`,
  `ai/**`→`pytest ai/tests`, `frontend/**`→`npm run build`+lint
- squash merge 기본, 머지 후 브랜치 삭제

### 머지는 항상 사람이 한다

에이전트가 만든 PR은 **자동으로 main에 머지되지 않는다.** CI 통과와 QA 에이전트의
"findings 0건" 보고는 머지 자격 조건이 아니라 "사람이 검토하기 좋은 상태로
준비됐다"는 신호일 뿐이다. 이유:
- CI green은 로직이 맞다는 보장이 아니다 (에이전트가 테스트도 같이 짰다면 더더욱)
- QA 에이전트는 구현 에이전트와 같은 모델 계열이라, 진짜 독립적인 사람 리뷰와
  달리 비슷한 사각지대를 공유할 수 있다
- 이 프로젝트는 세금/법률 도메인이라 잘못된 로직이 단순 버그가 아니라 잘못된
  세액공제 안내로 이어질 수 있다

자동화의 이득은 "봇이 알아서 머지"가 아니라 "PR이 이미 CI+QA 검증까지 끝난
상태로 올라와 있어서 사람이 빠르게 확인만 하고 누르면 되는 것"에 있다.

## GitHub 이슈/작업 자동화 금지

- 이슈 생성, 코드 구현 착수는 절대 자동으로 하지 않는다
- 버그를 발견하거나 개선점을 찾아도, 이슈를 만들거나 작업을 시작하지 않고 사용자에게 먼저 보고만 한다
- 이슈 생성은 사용자가 명시적으로 요청했을 때만 issue-creator 스킬로 진행
- 서브에이전트도 동일하게 적용: 작업 중 새로운 이슈 필요성을 발견해도 스스로 이슈를 만들지 않고, 발견 사실만 결과 요약에 포함해서 보고

## PR 생성 자동화 금지

- PR 생성은 사용자가 명시적으로 요청했을 때만 pr-creator 스킬로 진행한다 — 임의로 `git push`/`gh pr create`를 실행하지 않는다
- PR은 항상 사용자(@parking-been) 본인의 GitHub 계정으로만 생성한다 — 다른 계정이나 봇 토큰으로 생성하지 않는다
- push는 사용자 승인 후에만 진행 (자동 push 금지)
- merge는 pr-creator 스킬 범위 밖 — 사람이 직접 진행 (§"머지는 항상 사람이 한다" 참조)
- 서브에이전트도 동일하게 적용: 작업이 끝났어도 스스로 PR을 만들지 않고, 완료 사실만 결과 요약에 포함해서 보고

## 커밋 컨벤션

- 형식: `{타입}: {변경 내용 요약}`
- 타입: `feat`, `fix`, `refactor`, `chore`, `docs`, `test`, `perf`
- 제목은 50자 이내
- 이슈와 연결할 때: 본문에 `Refs #{번호}` (작업 진행 중) 또는 `Closes #{번호}` (그 이슈를 완료하는 커밋인 경우)
- `git add -A` / `git add .` / `git add --all` 금지 — 파일을 개별로 지정해서 add
- 커밋 전 린트 실행
- 커밋은 항상 사용자 본인 이름으로만 — `Co-Authored-By` 트레일러 금지

형식/제목 길이/`git add -A`/`Co-Authored-By` 규칙은 `.claude/hooks/check-commit-format.sh`
(PreToolUse 훅, `.claude/settings.json`에 등록)로 강제된다 — 위반하는 `git add`/
`git commit` 명령은 실행 전에 차단되고 어떤 형식이어야 하는지 안내 메시지가 표시된다.

## 새 기능 개발 시 워크플로우 제안

사용자가 새로운 기능 개발, 신규 API 추가, 새 화면 구현 등을 언급하면 바로 코드를 작성하지 말고 먼저 feature-workflow 흐름(기획→이슈→브랜치→구현→테스트코드작성→QA→PR)을 따를지 제안한다. "이 순서로 진행할까요, 아니면 바로 구현부터 시작할까요?"라고 묻는다. 사용자가 전체 흐름을 원하면 feature-workflow 스킬을 호출한다. 사용자가 스킵을 원하면 강권하지 않고 바로 작업을 진행한다. 이슈/브랜치/PR 생성과 push는 이 제안과 무관하게 항상 사용자의 명시적 승인이 필요하다.

## 디자인 원칙

UI 작업 시 frontend-design 스킬의 가이드라인(타이포그래피, 컬러, 레이아웃 원칙)을 따른다.
