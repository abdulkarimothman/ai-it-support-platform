import pytest
from pydantic import BaseModel

from it_support.ai.llm import MockLLM
from it_support.ai.structured import StructuredOutputError, ask_structured


class Answer(BaseModel):
    category: str


def test_valid_answer_with_extra_text():
    llm = MockLLM(['Sure! {"category": "mfa"}'])

    assert ask_structured(llm, "classify", Answer).category == "mfa"


def test_retries_after_invalid_answer():
    llm = MockLLM(["mfa", '{"category": "mfa"}'])

    assert ask_structured(llm, "classify", Answer).category == "mfa"
    assert len(llm.prompts) == 2


def test_gives_up_after_all_attempts():
    llm = MockLLM(["no", "no", "no"])

    with pytest.raises(StructuredOutputError):
        ask_structured(llm, "classify", Answer)
