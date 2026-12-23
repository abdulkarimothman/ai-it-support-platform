from it_support.ai.llm import MockLLM
from it_support.ai.triage import triage


def test_triage_returns_category_and_priority():
    llm = MockLLM(['{"category": "mfa", "priority": "high"}'])

    result = triage(llm, "No MFA codes", "I got a new phone.")

    assert result.category == "mfa"
    assert result.priority == "high"
    assert "I got a new phone." in llm.prompts[0]


def test_triage_rejects_unknown_category():
    llm = MockLLM(['{"category": "coffee", "priority": "high"}',
                   '{"category": "other", "priority": "low"}'])

    assert triage(llm, "Coffee", "The machine is broken.").category == "other"