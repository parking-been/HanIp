"""
Day 2/3: data/seed.cypher를 Neo4j Aura에 적재하고, LawClause 텍스트/임베딩/벡터 인덱스를
만드는 스크립트.

data/seed.cypher는 전부 MERGE로 작성돼 있어서 몇 번을 다시 실행해도 중복 노드/관계가
생기지 않는다.

실행 전: .env에 NEO4J_URI/NEO4J_USERNAME/NEO4J_PASSWORD/OPENAI_API_KEY 채우기.
"""

import logging
import os
from pathlib import Path

from dotenv import load_dotenv
from langchain_openai import OpenAIEmbeddings
from neo4j import GraphDatabase

load_dotenv(Path(__file__).resolve().parent.parent / ".env")

logger = logging.getLogger(__name__)

URI = os.environ["NEO4J_URI"]
USER = os.environ["NEO4J_USERNAME"]
PASSWORD = os.environ["NEO4J_PASSWORD"]

SEED_FILE = Path(__file__).resolve().parent.parent / "data" / "seed.cypher"
LAW_CLAUSES_DIR = Path(__file__).resolve().parent.parent / "data" / "law_clauses"

VECTOR_INDEX_NAME = "law_clause_embedding_idx"
EMBEDDING_MODEL = "text-embedding-3-small"
EMBEDDING_DIMENSIONS = 1536

# (law_name, article) <-> data/law_clauses/*.txt 파일명 매핑. seed.cypher의
# LawClause MERGE 키(law_name/article)와 정확히 일치해야 한다.
LAW_CLAUSES = [
    ("조세특례제한법", "제95조의2", "조특법_95조의2.txt"),
    ("소득세법", "제59조의4", "소득세법_59조의4.txt"),
    ("소득세법 시행령", "제118조의5", "소득세법시행령_118조의5.txt"),
    ("조세특례제한법", "제126조의2", "조특법_126조의2.txt"),
]


def load_law_clause_texts(session):
    for law_name, article, filename in LAW_CLAUSES:
        text = (LAW_CLAUSES_DIR / filename).read_text(encoding="utf-8")
        result = session.run(
            """
            MATCH (l:LawClause {law_name: $law_name, article: $article})
            SET l.text = $text
            """,
            law_name=law_name,
            article=article,
            text=text,
        )
        summary = result.consume()
        if summary.counters.properties_set == 0:
            raise RuntimeError(
                f"LawClause({law_name} {article})를 찾지 못했습니다 — "
                "seed.cypher가 먼저 실행됐는지, law_name/article 값이 일치하는지 확인하세요."
            )
    logger.info("LawClause 텍스트 로드 완료: %d개", len(LAW_CLAUSES))


def embed_law_clauses(session):
    records = list(
        session.run(
            """
            MATCH (l:LawClause)
            WHERE l.embedding IS NULL
            RETURN elementId(l) AS id, l.text AS text
            """
        )
    )
    if not records:
        logger.info("임베딩 대상 없음 (이미 전부 생성됨)")
        return

    embedder = OpenAIEmbeddings(model=EMBEDDING_MODEL)
    texts = [record["text"] for record in records]
    vectors = embedder.embed_documents(texts)

    for record, vector in zip(records, vectors):
        session.run(
            """
            MATCH (l:LawClause) WHERE elementId(l) = $id
            SET l.embedding = $embedding
            """,
            id=record["id"],
            embedding=vector,
        )
    logger.info("LawClause 임베딩 생성 완료: %d개", len(records))


def create_vector_index(session):
    session.run(
        f"""
        CREATE VECTOR INDEX {VECTOR_INDEX_NAME} IF NOT EXISTS
        FOR (l:LawClause) ON l.embedding
        OPTIONS {{
          indexConfig: {{
            `vector.dimensions`: {EMBEDDING_DIMENSIONS},
            `vector.similarity_function`: 'cosine'
          }}
        }}
        """
    ).consume()
    session.run("CALL db.awaitIndexes()").consume()
    logger.info("벡터 인덱스 생성 완료: %s", VECTOR_INDEX_NAME)


def verify_vector_search(session, question="안경 구입비도 의료비 공제 받을 수 있나요?"):
    embedder = OpenAIEmbeddings(model=EMBEDDING_MODEL)
    query_vector = embedder.embed_query(question)

    result = session.run(
        """
        CALL db.index.vector.queryNodes($index_name, 3, $query_vector)
        YIELD node, score
        RETURN node.law_name AS law_name, node.article AS article, score
        """,
        index_name=VECTOR_INDEX_NAME,
        query_vector=query_vector,
    )
    logger.info('벡터 검색 테스트 질문: "%s"', question)
    for record in result:
        logger.info(
            "  %s %s (score=%.4f)", record["law_name"], record["article"], record["score"]
        )


def main():
    logging.basicConfig(level=logging.INFO)
    seed_query = SEED_FILE.read_text(encoding="utf-8")

    driver = GraphDatabase.driver(URI, auth=(USER, PASSWORD))

    with driver.session() as session:
        session.execute_write(lambda tx: tx.run(seed_query).consume())
        logger.info("시드 데이터 적재 완료: %s", SEED_FILE.name)

        summary = session.run(
            """
            MATCH (t:Tag)-[:SUGGESTS]->(b:Benefit)
            OPTIONAL MATCH (b)-[:REQUIRES]->(c:Condition)
            OPTIONAL MATCH (b)-[:NEEDS_DOC]->(d:Document)
            OPTIONAL MATCH (b)-[:NEXT_ACTION]->(a:Action)
            RETURN t.name AS tag,
                   b.name AS benefit,
                   count(DISTINCT c) AS conditions,
                   count(DISTINCT d) AS docs,
                   count(DISTINCT a) AS actions
            ORDER BY tag
            """
        )
        logger.info("적재된 시나리오:")
        for record in summary:
            logger.info(
                "  %s -> %s (조건 %d개, 서류 %d개, 행동 %d개)",
                record["tag"],
                record["benefit"],
                record["conditions"],
                record["docs"],
                record["actions"],
            )

        load_law_clause_texts(session)
        embed_law_clauses(session)
        create_vector_index(session)
        verify_vector_search(session)

    driver.close()
    logger.info("Day 3 완료 기준: 위 벡터 검색 결과 상위에 소득세법 시행령 제118조의5가 나오는지 확인")


if __name__ == "__main__":
    main()
