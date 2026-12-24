from it_support.models import Ticket
from it_support.models import TicketStatus as S

ALLOWED_TRANSITIONS = {
    S.new: {S.triaged},
    S.triaged: {S.investigating},
    S.investigating: {S.awaiting_approval, S.resolved, S.escalated},
    S.awaiting_approval: {S.resolving, S.investigating, S.escalated},
    S.resolving: {S.resolved, S.escalated},
    S.escalated: {S.investigating},
    S.resolved: {S.closed, S.investigating},
    S.closed: set(),
}


class InvalidTransition(Exception):
    pass


def change_status(ticket: Ticket, new_status: S) -> None:
    if new_status not in ALLOWED_TRANSITIONS[ticket.status]:
        raise InvalidTransition(f"Cannot move from {ticket.status} to {new_status}")
    ticket.status = new_status
