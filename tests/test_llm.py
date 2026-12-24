from it_support.ai.llm import MockLLM


def test_mock_returns_answers_in_order():
    llm = MockLLM(["first", "second"])

    assert llm.complete("a") == "first"
    assert llm.complete("b") == "second"
    assert llm.prompts == ["a", "b"]
