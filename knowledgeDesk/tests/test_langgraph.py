from ai_engine.graph.workflow import workflow


def test_document_question_routing():

    result = workflow.invoke({
        "question": "What is the leave policy?",
        "question_type": "",
        "answer": "",
        "sources": []
    })

    assert result["question_type"] == "document"
    assert result["answer"] != ""


def test_relationship_question_routing():

    result = workflow.invoke({
        "question": "Who manages the payment system?",
        "question_type": "",
        "answer": "",
        "sources": []
    })

    assert result["question_type"] == "relationship"
    assert "knowledge graph branch" in result["answer"]
