import json
from typing import TypeVar

from pydantic import BaseModel, ValidationError

from it_support.ai.llm import LLMProvider

T = TypeVar("T", bound=BaseModel)


class StructuredOutputError(Exception):
    pass


def ask_structured(llm: LLMProvider, prompt: str, schema: type[T], attempts: int = 3) -> T:
    full_prompt = (
        f"{prompt}\n\nReply with one JSON object only, matching this JSON schema:\n"
        f"{json.dumps(schema.model_json_schema())}"
    )
    message = full_prompt

    for _ in range(attempts):
        answer = llm.complete(message)
        json_text = answer[answer.find("{") : answer.rfind("}") + 1]
        try:
            return schema.model_validate_json(json_text)
        except ValidationError as error:
            message = f"{full_prompt}\n\nYour last reply was invalid:\n{error}\nTry again."

    raise StructuredOutputError(f"No valid answer after {attempts} attempts")
