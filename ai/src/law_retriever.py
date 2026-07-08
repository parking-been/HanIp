"""
Day 5 파이프라인 ③: 카탈로그 밖 자유 질문에 대해 LawClause 벡터 인덱스로 관련 조문을 찾는다.

혜택이 매칭된 경우의 법적 근거(BASED_ON)는 이미 graph_search.py의 build_benefit_report()가
가져오므로, 이 파일은 벡터 검색(자유 질문 fallback)만 담당한다. graph_setup.py의
verify_vector_search()와 같은 패턴이지만, print 대신 데이터를 반환해 recommender.py에서
그대로 답변 생성에 쓸 수 있게 한다.
"""

import os
from pathlib import Path

from dotenv import load_dotenv
from langchain_openai import OpenAIEmbeddings
from neo4j import GraphDatabase

load_dotenv(Path(__file__).resolve().parent.parent / ".env")

VECTOR_INDEX_NAME = "law_clause_embedding_idx"
EMBEDDING_MODEL = "text-embedding-3-small"


def vector_search_law_clauses(session, question: str, k: int = 3) -> list[dict]:
    embedder = OpenAIEmbeddings(model=EMBEDDING_MODEL)
    query_vector = embedder.embed_query(question)

    result = session.run(
        """
        CALL db.index.vector.queryNodes($index_name, $k, $query_vector)
        YIELD node, score
        RETURN node.law_name AS law_name, node.article AS article,
               node.text AS text, score
        """,
        index_name=VECTOR_INDEX_NAME,
        k=k,
        query_vector=query_vector,
    )
    return [record.data() for record in result]


def main():
    URI = os.environ["NEO4J_URI"]
    USER = os.environ["NEO4J_USERNAME"]
    PASSWORD = os.environ["NEO4J_PASSWORD"]

    question = "안경 구입비도 의료비 공제 받을 수 있나요?"
    driver = GraphDatabase.driver(URI, auth=(USER, PASSWORD))
    with driver.session() as session:
        results = vector_search_law_clauses(session, question)
        print(f'벡터 검색 테스트 질문: "{question}"')
        for r in results:
            print(f"  {r['law_name']} {r['article']} (score={r['score']:.4f})")
    driver.close()


if __name__ == "__main__":
    main()
