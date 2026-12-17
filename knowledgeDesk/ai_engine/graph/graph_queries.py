
from ai_engine.graph.neo4j_service import run_query


def find_system_manager(system_name):

    query = """
    MATCH (e:Employee)-[:MANAGES]->(s:System)
    WHERE s.name = $system_name
    RETURN e.name AS manager, e.role AS role
    """

    return run_query(query, {"system_name": system_name})


def find_system_owner(system_name):

    query = """
    MATCH (t:Team)-[:OWNS]->(s:System)
    WHERE s.name = $system_name
    RETURN t.name AS owning_team
    """

    return run_query(query, {"system_name": system_name})


def find_system_in_question(question):

    query = """
    MATCH (s:System)
    RETURN s.name AS system_name
    """

    systems = run_query(query)

    question_lower = question.lower()

    for item in systems:

        system_name = item["system_name"]

        if system_name.lower() in question_lower:
            return system_name

    return None
