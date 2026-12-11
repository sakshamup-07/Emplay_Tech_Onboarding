import pytest
from pydantic import ValidationError
from async_service.schemas import TaskCreate


@pytest.fixture
def valid_task_data():
    return {
        "title": "Learn asyncio",
        "description": "Practice async Python"
    }


def test_valid_task(valid_task_data):
    task = TaskCreate(**valid_task_data)

    assert task.title == "Learn asyncio"
    assert task.description == "Practice async Python"


def test_title_strips_whitespace():
    task = TaskCreate(title="  Learn Django  ")

    assert task.title == "Learn Django"


def test_empty_title():
    with pytest.raises(ValidationError):
        TaskCreate(title="   ")


def test_missing_title():
    with pytest.raises(ValidationError):
        TaskCreate(description="No title provided")