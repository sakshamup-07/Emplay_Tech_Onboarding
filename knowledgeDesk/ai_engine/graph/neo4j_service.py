
import os
from pathlib import Path

from dotenv import load_dotenv
from neo4j import GraphDatabase


PROJECT_ROOT = Path(__file__).resolve().parents[2]
load_dotenv(PROJECT_ROOT / ".env")


_driver = None


def get_neo4j_driver():

    global _driver

    if _driver is None:

        uri = os.getenv("NEO4J_URI")
        username = os.getenv("NEO4J_USER")
        password = os.getenv("NEO4J_PASSWORD")

        if not uri or not username or not password:
            raise ValueError("Neo4j configuration missing in .env")

        _driver = GraphDatabase.driver(
            uri,
            auth=(username, password)
        )

    return _driver


def verify_connection():

    driver = get_neo4j_driver()

    driver.verify_connectivity()

    return True


def run_query(query, parameters=None):

    driver = get_neo4j_driver()

    with driver.session(database="neo4j") as session:

        result = session.run(
            query,
            parameters or {}
        )

        return [record.data() for record in result]


def close_neo4j_connection():

    global _driver

    if _driver is not None:
        _driver.close()
        _driver = None
