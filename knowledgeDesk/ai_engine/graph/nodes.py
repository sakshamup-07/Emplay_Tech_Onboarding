
from ai_engine.graph.state import KnowledgeDeskState
from ai_engine.qa_service import answer_question

from ai_engine.graph.graph_queries import (
    find_system_manager,
    find_system_owner,
    find_system_in_question
)


def classify_question(state: KnowledgeDeskState):

    question = state["question"].lower()

    relationship_keywords = [
        "who manages",
        "who owns",
        "who is responsible",
        "who handles",
        "owner of",
        "manager of",
        "which team owns",
        "which team is responsible"
    ]

    question_type = "document"

    for keyword in relationship_keywords:

        if keyword in question:
            question_type = "relationship"
            break

    return {
        "question_type": question_type
    }


def answer_from_documents(state: KnowledgeDeskState):

    result = answer_question(state["question"])

    return {
        "answer": result["answer"],
        "sources": result["sources"]
    }


def answer_from_graph(state: KnowledgeDeskState):

    question = state["question"]

    # Identify the system mentioned in the question.
    system_name = find_system_in_question(question)

    if not system_name:
        return {
            "answer": "I couldn't identify a system mentioned in your question.",
            "sources": []
        }

    question_lower = question.lower()

    # Check whether the user is asking about the owning team.
    owner_keywords = [
        "who owns",
        "owner of",
        "which team owns",
        "which team is responsible"
    ]

    if any(keyword in question_lower for keyword in owner_keywords):

        results = find_system_owner(system_name)

        if not results:
            answer = f"I couldn't find the owning team for {system_name}."

        else:
            team = results[0]["owning_team"]
            answer = f"The {team} team owns the {system_name}."

    else:

        results = find_system_manager(system_name)

        if not results:
            answer = f"I couldn't find a manager for {system_name}."

        else:
            manager = results[0]["manager"]
            role = results[0]["role"]

            answer = (
                f"{manager} manages the {system_name}. "
                f"Their role is {role}."
            )

    return {
        "answer": answer,
        "sources": []
    }
