
from ai_engine.graph.state import KnowledgeDeskState
from ai_engine.qa_service import answer_question


def classify_question(state: KnowledgeDeskState):

    question = state["question"].lower()

    relationship_keywords = [
        "who manages",
        "who owns",
        "who is responsible",
        "who handles",
        "owner of",
        "manager of"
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

    return {
        "answer": (
            "Relationship lookup is not configured yet. "
            "The question has been routed to the knowledge graph branch."
        ),
        "sources": []
    }
