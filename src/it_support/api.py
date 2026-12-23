from typing import Annotated

from fastapi import Depends, FastAPI, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from it_support.db import make_engine
from it_support.models import Ticket, User
from it_support.schemas import TicketCreate, TicketRead, TicketStatusUpdate
from it_support.tickets import InvalidTransition, change_status

app = FastAPI(title="AI IT Support Platform")
engine = make_engine()


def get_session():
    with Session(engine) as session:
        yield session

SessionDep = Annotated[Session, Depends(get_session)]

@app.get("/health")
def health():
    return {"status": "ok"}


@app.get("/tickets", response_model=list[TicketRead])
def list_tickets(session: SessionDep):
    return session.scalars(select(Ticket).order_by(Ticket.id)).all()


@app.get("/tickets/{ticket_id}", response_model=TicketRead)
def get_ticket(ticket_id: int, session: SessionDep):
    ticket = session.get(Ticket, ticket_id)
    if ticket is None:
        raise HTTPException(status_code=404, detail="Ticket not found")
    return ticket


@app.post("/tickets", response_model=TicketRead, status_code=201)
def create_ticket(data: TicketCreate, session: SessionDep):
    if session.get(User, data.requester_id) is None:
        raise HTTPException(status_code=404, detail="User not found")

    ticket = Ticket(**data.model_dump())
    session.add(ticket)
    session.commit()
    return ticket

@app.patch("/tickets/{ticket_id}", response_model=TicketRead)
def update_status(
    ticket_id: int, data: TicketStatusUpdate, session: SessionDep
):
    ticket = session.get(Ticket, ticket_id)
    if ticket is None:
        raise HTTPException(status_code=404, detail="Ticket not found")
    try:
        change_status(ticket, data.status)
    except InvalidTransition as error:
        raise HTTPException(status_code=409, detail=str(error)) from error
    session.commit()
    return ticket