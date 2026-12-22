from datetime import UTC, datetime
from enum import StrEnum

from sqlalchemy import JSON, CheckConstraint, Enum, ForeignKey
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column


def db_enum(enum):
    return Enum(enum, native_enum=False, create_constraint=True)

def now():
    return datetime.now(UTC)     # pass "now" without (), so SQLAlchemy calls it for every new row

class ServiceStatus(StrEnum):
    up = "up"
    degraded = "degraded"
    down = "down"

class AccountStatus(StrEnum):
    active = "active"
    locked = "locked"
    disabled = "disabled"

class Role(StrEnum):
    employee = "employee"
    it_support = "it_support"
    it_admin = "it_admin"



class Category(StrEnum):
    vpn = "vpn"
    mfa = "mfa"
    dns = "dns"
    email = "email"
    account_lockout = "account_lockout"
    other = "other"

class Priority(StrEnum):
    low = "low"
    medium = "medium"
    high = "high"


class TicketStatus(StrEnum):
    new = "new"
    triaged = "triaged"
    investigating = "investigating"
    awaiting_approval = "awaiting_approval"
    resolving = "resolving"
    resolved = "resolved"
    closed = "closed"
    escalated = "escalated"

class Agent(StrEnum):
    triage = "triage"
    diagnostic = "diagnostic"
    resolution = "resolution"


class StepType(StrEnum):
    classification = "classification"
    retrieval = "retrieval"
    tool_call = "tool_call"
    diagnosis = "diagnosis"
    proposal = "proposal"


class ApprovalStatus(StrEnum):
    pending = "pending"
    approved = "approved"
    rejected = "rejected"
    expired = "expired"


class Actor(StrEnum):
    agent = "agent"
    user = "user"


class Decision(StrEnum):
    allowed = "allowed"
    denied = "denied"
    executed = "executed"
    failed = "failed"

class Base(DeclarativeBase):
    pass


class Department(Base):
    __tablename__ = "departments"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(unique=True)

class Service(Base):
    __tablename__ = "services"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(unique=True)
    status: Mapped[ServiceStatus] = mapped_column(db_enum(ServiceStatus))

class User(Base):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str]
    email: Mapped[str] = mapped_column(unique=True)
    department_id: Mapped[int] = mapped_column(ForeignKey("departments.id"))
    role: Mapped[Role] = mapped_column(db_enum(Role))
    account_status: Mapped[AccountStatus] = mapped_column(db_enum(AccountStatus))
    mfa_enabled: Mapped[bool]

class Ticket(Base):
    __tablename__ = "tickets"

    id: Mapped[int] = mapped_column(primary_key=True)
    requester_id: Mapped[int] = mapped_column(ForeignKey("users.id"))
    title: Mapped[str]
    description: Mapped[str]
    category: Mapped[Category] = mapped_column(db_enum(Category), default=Category.other)
    priority: Mapped[Priority] = mapped_column(db_enum(Priority), default=Priority.medium)
    status: Mapped[TicketStatus] = mapped_column(db_enum(TicketStatus), default=TicketStatus.new)
    assigned_to: Mapped[int | None] = mapped_column(ForeignKey("users.id"))
    created_at: Mapped[datetime] = mapped_column(default=now)
    updated_at: Mapped[datetime] = mapped_column(
        default=now, onupdate=now
    )


class Investigation(Base):
    __tablename__ = "investigations"

    id: Mapped[int] = mapped_column(primary_key=True)
    ticket_id: Mapped[int] = mapped_column(ForeignKey("tickets.id"))
    agent: Mapped[Agent] = mapped_column(db_enum(Agent))
    step_type: Mapped[StepType] = mapped_column(db_enum(StepType))
    content: Mapped[dict] = mapped_column(JSON)
    sources: Mapped[list] = mapped_column(JSON, default=list)
    created_at: Mapped[datetime] = mapped_column(default=now)


class ApprovalRequest(Base):
    __tablename__ = "approval_requests"
    __table_args__ = (
        CheckConstraint("approver_id != requested_by", name="separation_of_duties"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    ticket_id: Mapped[int] = mapped_column(ForeignKey("tickets.id"))
    requested_by: Mapped[int] = mapped_column(ForeignKey("users.id"))
    tool_name: Mapped[str]
    arguments: Mapped[dict] = mapped_column(JSON)
    arguments_hash: Mapped[str]
    status: Mapped[ApprovalStatus] = mapped_column(
        db_enum(ApprovalStatus), default=ApprovalStatus.pending
    )
    approver_id: Mapped[int | None] = mapped_column(ForeignKey("users.id"))
    expires_at: Mapped[datetime]
    used_at: Mapped[datetime | None]
    created_at: Mapped[datetime] = mapped_column(default=now)
    decided_at: Mapped[datetime | None]


class AuditLog(Base):
    __tablename__ = "audit_logs"

    id: Mapped[int] = mapped_column(primary_key=True)
    timestamp: Mapped[datetime] = mapped_column(default=now)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"))
    ticket_id: Mapped[int | None] = mapped_column(ForeignKey("tickets.id"))
    actor: Mapped[Actor] = mapped_column(db_enum(Actor))
    tool_name: Mapped[str]
    decision: Mapped[Decision] = mapped_column(db_enum(Decision))
    reason: Mapped[str]
    approval_id: Mapped[int | None] = mapped_column(ForeignKey("approval_requests.id"))
    details: Mapped[dict] = mapped_column(JSON, default=dict)