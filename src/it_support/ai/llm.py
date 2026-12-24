from typing import Protocol

from langchain_ollama import ChatOllama


class LLMProvider(Protocol):
    def complete(self, prompt: str) -> str: ...


class MockLLM:
    """Returns prepared answers, so tests run without a real model."""

    def __init__(self, responses: list[str]):
        self.responses = list(responses)
        self.prompts: list[str] = []

    def complete(self, prompt: str) -> str:
        self.prompts.append(prompt)
        return self.responses.pop(0)


class OllamaLLM:
    def __init__(self, model: str = "llama3.1"):
        self.client = ChatOllama(model=model, temperature=0)

    def complete(self, prompt: str) -> str:
        return self.client.invoke(prompt).content
