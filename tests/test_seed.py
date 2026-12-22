import pytest
from sqlalchemy import func, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from it_support.db import make_engine
from it_support.models import Department, Service, Ticket, User
from it_support.seed import seed


@pytest.fixture
def engine(tmp_path):
    engine = make_engine(f"sqlite:///{tmp_path / 'test.db'}")
    seed(engine)
    return engine


def count(engine, model):
    with Session(engine) as session:
        return session.scalar(select(func.count()).select_from(model))


def test_seed_twice_does_not_duplicate(engine):
    assert seed(engine) is False
    assert count(engine, Department) == 5
    assert count(engine, User) == 50
    assert count(engine, Service) == 10
    assert count(engine, Ticket) == 20


def test_special_cases(engine):
    with Session(engine) as session:
        assert session.get(User, 9).account_status == "locked"
        assert session.get(User, 11).mfa_enabled is False
        assert session.get(User, 15).account_status == "disabled"


def test_unknown_requester_is_rejected(engine):
    with Session(engine) as session:
        session.add(Ticket(requester_id=999, title="x", description="x"))
        with pytest.raises(IntegrityError):
            session.commit()
