
from unittest.mock import patch

from ai_engine.graph.workflow import workflow


def invoke_workflow(question):

    return workflow.invoke({
        "question": question,
        "question_type": "",
        "answer": "",
        "sources": []
    })


@patch("ai_engine.graph.nodes.answer_question")
def test_document_question_routing(mock_answer):

    mock_answer.return_value = {
        "answer": "Employees work 40 hours per week.",
        "sources": [{"document_title": "Work Policy", "page": 3}]
    }

    result = invoke_workflow("What are the working hours?")

    assert result["question_type"] == "document"
    assert result["answer"] == "Employees work 40 hours per week."
    assert len(result["sources"]) == 1

    mock_answer.assert_called_once()


@patch("ai_engine.graph.nodes.find_system_manager")
@patch("ai_engine.graph.nodes.find_system_in_question")
def test_relationship_manager_question(mock_system, mock_manager):

    mock_system.return_value = "Payment System"

    mock_manager.return_value = [
        {
            "manager": "Rahul",
            "role": "Backend Developer"
        }
    ]

    result = invoke_workflow("Who manages the Payment System?")

    assert result["question_type"] == "relationship"
    assert "Rahul" in result["answer"]
    assert "Payment System" in result["answer"]

    mock_manager.assert_called_once_with("Payment System")


@patch("ai_engine.graph.nodes.find_system_owner")
@patch("ai_engine.graph.nodes.find_system_in_question")
def test_relationship_owner_question(mock_system, mock_owner):

    mock_system.return_value = "Inventory System"

    mock_owner.return_value = [
        {"owning_team": "Platform"}
    ]

    result = invoke_workflow("Which team owns the Inventory System?")

    assert result["question_type"] == "relationship"
    assert "Platform" in result["answer"]
    assert "Inventory System" in result["answer"]

    mock_owner.assert_called_once_with("Inventory System")


@patch("ai_engine.graph.nodes.find_system_in_question")
def test_unknown_system_question(mock_system):

    mock_system.return_value = None

    result = invoke_workflow("Who manages the Unknown System?")

    assert result["question_type"] == "relationship"
    assert "couldn't identify a system" in result["answer"]
