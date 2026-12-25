from typing import NotRequired, TypedDict

import httpx
from langgraph.graph import END, START, StateGraph
from langgraph.types import RetryPolicy
from sqlalchemy.orm import Session

from it_support.ai.structured import StructuredOutputError
from it_support.ai.triage import TriageResult, triage
from it_support.models import Agent, Investigation, StepType, Ticket, TicketStatus
from it_support.tickets import change_status


class TriageState(TypedDict):
    ticket_id: int
    result: NotRequired[TriageResult]
    error: NotRequired[str]


def make_triage_node(llm, engine):
    def triage_node(state: TriageState):
        with Session(engine) as session:
            ticket = session.get(Ticket, state["ticket_id"])
            if ticket is None:
                raise ValueError(f"Ticket {state['ticket_id']} not found")
            if ticket.status != TicketStatus.new:
                raise ValueError(f"Ticket {ticket.id} is {ticket.status}, not new")
            title, description = ticket.title, ticket.description

        try:
            return {"result": triage(llm, title, description)}
        except StructuredOutputError as error:
            return {"error": str(error)}

    return triage_node


def make_save_node(engine):
    def save_node(state: TriageState):
        with Session(engine) as session, session.begin():
            ticket = session.get(Ticket, state["ticket_id"])

            if "result" in state:
                result = state["result"]
                change_status(ticket, TicketStatus.triaged)
                ticket.category = result.category
                ticket.priority = result.priority
                content = result.model_dump(mode="json")
            else:
                content = {"error": state["error"]}

            session.add(
                Investigation(
                    ticket_id=ticket.id,
                    agent=Agent.triage,
                    step_type=StepType.classification,
                    content=content,
                )
            )

        return {}

    return save_node


def build_graph(llm, engine):
    retry = RetryPolicy(
        max_attempts=3,
        initial_interval=2.0,
        retry_on=(httpx.ConnectError, ConnectionError),
    )

    graph = StateGraph(TriageState)
    graph.add_node("triage", make_triage_node(llm, engine), retry_policy=retry)
    graph.add_node("save", make_save_node(engine))
    graph.add_edge(START, "triage")
    graph.add_edge("triage", "save")
    graph.add_edge("save", END)
    return graph.compile()
