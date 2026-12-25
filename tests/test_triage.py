from it_support.ai.llm import MockLLM
from it_support.ai.triage import triage


def test_triage_returns_category_and_priority():
    llm = MockLLM(['{"category": "mfa", "priority": "high", "reason": "User cannot sign in."}'])

    result = triage(llm, "No MFA codes", "I got a new phone.")

    assert result.category == "mfa"
    assert result.priority == "high"
    assert result.reason == "User cannot sign in."
    assert "I got a new phone." in llm.prompts[0]


def test_triage_rejects_unknown_category():
    llm = MockLLM(
        [
            '{"category": "coffee", "priority": "high", "reason": "Coffee issue."}',
            '{"category": "other", "priority": "low", "reason": "Not an IT problem."}',
        ]
    )

    assert triage(llm, "Coffee", "The machine is broken.").category == "other"
