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
