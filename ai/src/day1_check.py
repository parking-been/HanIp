"""
Day 1 완료 기준 체크 스크립트.

이 스크립트가 에러 없이 끝까지 돌면 Day 1 목표(Neo4j 연결 + 노드 생성/조회)를
달성한 것으로 본다.

실행 전:
1. .env.example을 .env로 복사하고 실제 값 채우기
2. pip install -r requirements.txt
"""

import os
from pathlib import Path

from dotenv import load_dotenv
from neo4j import GraphDatabase

load_dotenv(Path(__file__).resolve().parent.parent / ".env")

URI = os.environ["NEO4J_URI"]
USER = os.environ["NEO4J_USERNAME"]
PASSWORD = os.environ["NEO4J_PASSWORD"]


def main():
    driver = GraphDatabase.driver(URI, auth=(USER, PASSWORD))

    with driver.session() as session:
        # 1. 연결 확인
        result = session.run("RETURN 'Neo4j 연결 성공' AS message")
        print(result.single()["message"])

        # 2. 테스트 노드 생성 (Day 1 실습: CREATE)
        session.run(
            """
            MERGE (t:Tag {name: "테스트태그"})
            MERGE (b:Benefit {name: "테스트혜택", summary: "Day1 연결 테스트용"})
            MERGE (t)-[:SUGGESTS]->(b)
            """
        )
        print("테스트 노드 생성 완료 (Tag, Benefit, SUGGESTS 관계)")

        # 3. 테스트 노드 조회 (Day 1 실습: MATCH)
        result = session.run(
            """
            MATCH (t:Tag {name: "테스트태그"})-[:SUGGESTS]->(b:Benefit)
            RETURN t.name AS tag, b.name AS benefit, b.summary AS summary
            """
        )
        for record in result:
            print(f"조회 결과: {record['tag']} -> {record['benefit']} ({record['summary']})")

        # 4. 정리 (테스트 노드 삭제 — 실제 시드 데이터와 섞이지 않도록)
        session.run(
            """
            MATCH (t:Tag {name: "테스트태그"})-[:SUGGESTS]->(b:Benefit {name: "테스트혜택"})
            DETACH DELETE t, b
            """
        )
        print("테스트 노드 정리 완료")

    driver.close()
    print("\n✅ Day 1 완료 기준 충족: Neo4j 연결, CREATE, MATCH, DELETE 모두 성공")


if __name__ == "__main__":
    main()
