
from langgraph.graph import StateGraph, START, END

from ai_engine.graph.state import KnowledgeDeskState

from ai_engine.graph.nodes import (
    classify_question,
    answer_from_documents,
    answer_from_graph
)


def route_question(state: KnowledgeDeskState):

    if state["question_type"] == "relationship":
        return "relationship"

    return "document"


builder = StateGraph(KnowledgeDeskState)

builder.add_node("classifier", classify_question)
builder.add_node("document", answer_from_documents)
builder.add_node("relationship", answer_from_graph)

builder.add_edge(START, "classifier")

builder.add_conditional_edges(
    "classifier",
    route_question,
    {
        "document": "document",
        "relationship": "relationship"
    }
)

builder.add_edge("document", END)
builder.add_edge("relationship", END)

workflow = builder.compile()
