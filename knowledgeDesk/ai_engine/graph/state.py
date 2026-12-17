from typing import TypedDict


class KnowledgeDeskState(TypedDict):

    question: str

    question_type: str

    answer: str

    sources: list
