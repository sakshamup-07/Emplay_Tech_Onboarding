from ai_engine.graph.state import KnowledgeDeskState
from ai_engine.qa_service import answer_question

from ai_engine.graph.graph_queries import (
    find_system_manager,
    find_system_owner,
    find_system_in_question,
    find_team_members,
    find_team_in_question
)


def classify_question(state: KnowledgeDeskState):

    question = state["question"].lower()

    membership_keywords = [
        "who is in",
        "who are in",
        "who belongs to",
        "who is part of",
        "who are part of",
        "members of",
        "employees in",
        "who works in",
        "who work in"
    ]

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

    if any(keyword in question for keyword in membership_keywords):
        question_type = "relationship"

    elif any(keyword in question for keyword in relationship_keywords):
        question_type = "relationship"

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
    question_lower = question.lower()

    membership_keywords = [
        "who is in",
        "who are in",
        "who belongs to",
        "who is part of",
        "who are part of",
        "members of",
        "employees in",
        "who works in",
        "who work in"
    ]

    if any(keyword in question_lower for keyword in membership_keywords):

        team_name = find_team_in_question(question)

        if not team_name:
            return {
                "answer": "I couldn't identify a team mentioned in your question.",
                "sources": []
            }

        results = find_team_members(team_name)

        if not results:
            answer = f"I couldn't find any employees in the {team_name} team."

        else:
            members = [
                f"{item['name']} ({item['role']})"
                for item in results
            ]

            answer = (
                f"The following employees belong to the {team_name} team: "
                + ", ".join(members) + "."
            )

        return {
            "answer": answer,
            "sources": []
        }

    system_name = find_system_in_question(question)

    if not system_name:

        team_name = find_team_in_question(question)

        if team_name:
            return {
                "answer": (
                    f"{team_name} is a team, not a system. "
                    "The requested manager or ownership relationship "
                    "is not recorded for this team."
                ),
                "sources": []
            }

        return {
            "answer": "I couldn't identify a system mentioned in your question.",
            "sources": []
        }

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
