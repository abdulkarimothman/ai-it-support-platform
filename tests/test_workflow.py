import pytest
from sqlalchemy import select
from sqlalchemy.orm import Session

from it_support.ai.llm import MockLLM
from it_support.db import make_engine
from it_support.models import Investigation, Ticket
from it_support.seed import seed
from it_support.workflow import build_graph


@pytest.fixture
def engine(tmp_path):
    engine = make_engine(f"sqlite:///{tmp_path / 'test.db'}")
    seed(engine)
    return engine


def load(engine, ticket_id):
    with Session(engine) as session:
        ticket = session.get(Ticket, ticket_id)
        query = select(Investigation).where(Investigation.ticket_id == ticket_id)
        steps = [step.content for step in session.scalars(query)]
        return ticket, steps


def test_success_updates_ticket_and_stores_step(engine):
    llm = MockLLM(['{"category": "mfa", "priority": "high", "reason": "Cannot sign in."}'])

    build_graph(llm, engine).invoke({"ticket_id": 1})

    ticket, steps = load(engine, 1)
    assert ticket.status == "triaged"
    assert ticket.category == "mfa"
    assert ticket.priority == "high"
    assert steps == [{"category": "mfa", "priority": "high", "reason": "Cannot sign in."}]


def test_invalid_answers_keep_ticket_new(engine):
    llm = MockLLM(["no", "no", "no"])

    build_graph(llm, engine).invoke({"ticket_id": 1})

    ticket, steps = load(engine, 1)
    assert ticket.status == "new"
    assert steps == [{"error": "No valid answer after 3 attempts"}]


def test_ticket_that_is_not_new_is_rejected(engine):
    llm = MockLLM([])

    with pytest.raises(ValueError, match="not new"):
        build_graph(llm, engine).invoke({"ticket_id": 20})

    assert llm.prompts == []
    assert load(engine, 20)[1] == []
