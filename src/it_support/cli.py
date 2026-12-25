import argparse
import os

import httpx
from dotenv import load_dotenv

from it_support.ai.llm import OllamaLLM
from it_support.db import make_engine
from it_support.workflow import build_graph


def main():
    parser = argparse.ArgumentParser(description="Triage one ticket.")
    parser.add_argument("ticket_id", type=int)
    args = parser.parse_args()

    load_dotenv()
    llm = OllamaLLM(os.getenv("OLLAMA_MODEL", "llama3.1"))
    graph = build_graph(llm, make_engine())

    try:
        state = graph.invoke({"ticket_id": args.ticket_id})
    except ValueError as error:
        raise SystemExit(str(error)) from error
    except (httpx.ConnectError, ConnectionError) as error:
        raise SystemExit("Cannot reach Ollama. Is it running?") from error

    if "error" in state:
        raise SystemExit(f"Triage failed: {state['error']}")

    result = state["result"]
    print(f"Ticket {args.ticket_id} triaged")
    print(f"Category: {result.category}")
    print(f"Priority: {result.priority}")
    print(f"Reason:   {result.reason}")


if __name__ == "__main__":
    main()
