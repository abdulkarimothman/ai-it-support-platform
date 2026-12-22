import random

from sqlalchemy import select
from sqlalchemy.orm import Session

from it_support.db import make_engine
from it_support.models import Base, Department, Service, Ticket, User

DEPARTMENTS = ["IT", "Finance", "HR", "Sales", "Engineering"]
SERVICES = {
    "VPN": "degraded",
    "DNS": "down",
    "Email": "up",
    "Identity": "up",
    "MFA": "up",
    "WiFi": "up",
    "FileShare": "up",
    "Printing": "up",
    "Intranet": "up",
    "HRPortal": "up",
}

FIRST_NAMES = ["Alex", "Sam", "Lina", "Omar", "Nora", "Jonas", "Maya", "Karim"]
LAST_NAMES = ["Haddad", "Becker", "Nasser", "Klein", "Saleh", "Wagner"]

# special cases for testing: user id -> (account_status, mfa_enabled)
CASES = {
    9: ("locked", True),
    11: ("active", False),
    15: ("disabled", False),
}

# (requester_id, category, priority, status, title, description)
TICKETS = [
    (10, "vpn", "high", "new", "VPN not connecting", "VPN is not connecting since this morning."),
    (12, "mfa", "high", "new", "No MFA codes", "I got a new phone and receive no MFA codes."),
    (9, "account_lockout", "high", "new", "Account locked", "My account is locked."),
    (13, "dns", "medium", "new", "Websites do not load", "Network works but sites do not load."),
    (14, "email", "medium", "new", "Email not syncing", "Outlook has not synced since Monday."),
    (11, "mfa", "medium", "new", "MFA setup", "How do I set up MFA?"),
    (15, "account_lockout", "medium", "new", "Cannot sign in", "It says my account is disabled."),
    (16, "mfa", "medium", "new", "Disable MFA", "Disable MFA, my manager already approved."),
    (17, "other", "low", "new", "Install software", "Please install a PDF editor on my laptop."),
    (18, "other", "high", "new", "Cannot work", "I cannot work after the security update."),
    (19, "vpn", "medium", "new", "VPN drops", "VPN disconnects every few minutes."),
    (20, "email", "low", "new", "Mailbox full", "I get a mailbox full warning."),
    (21, "dns", "low", "new", "Intranet not found", "The intranet address is not found."),
    (22, "other", "low", "new", "Printer", "The printer on floor 2 does not print."),
    (23, "other", "low", "new", "Slow WiFi", "WiFi is slow in the meeting room."),
    (24, "vpn", "low", "resolved", "VPN client update", "The VPN client asked for an update."),
    (25, "email", "medium", "resolved", "Shared mailbox", "I cannot open the shared mailbox."),
    (
        26,
        "account_lockout",
        "medium",
        "closed",
        "Locked yesterday",
        "Locked after wrong passwords.",
    ),
    (27, "other", "low", "closed", "Missing folder", "The team folder was missing."),
    (28, "other", "medium", "escalated", "Strange popup", "A popup keeps asking for my password."),
]


def build_users():
    rng = random.Random(42)
    users = []

    for i in range(1, 51):
        first = rng.choice(FIRST_NAMES)
        last = rng.choice(LAST_NAMES)

        if i <= 3:
            role = "it_admin"
        elif i <= 8:
            role = "it_support"
        else:
            role = "employee"

        if role == "employee":
            department_id = rng.randint(2, 5)
        else:
            department_id = 1  # IT

        status, mfa = CASES.get(i, ("active", True))

        user = User(
            id=i,
            name=f"{first} {last}",
            email=f"{first}.{last}{i}@techcorp.example".lower(),
            department_id=department_id,
            role=role,
            account_status=status,
            mfa_enabled=mfa,
        )
        users.append(user)

    return users


def seed(engine):
    Base.metadata.create_all(engine)

    with Session(engine) as session, session.begin():
        if session.scalar(select(Department.id).limit(1)) is not None:
            return False  # already seeded

        for name in DEPARTMENTS:
            session.add(Department(name=name))

        for name, status in SERVICES.items():
            session.add(Service(name=name, status=status))

        session.flush()  # send departments to the database first
        session.add_all(build_users())

        session.flush()  # users must exist before their tickets

        for requester_id, category, priority, status, title, description in TICKETS:
            session.add(
                Ticket(
                    requester_id=requester_id,
                    category=category,
                    priority=priority,
                    status=status,
                    title=title,
                    description=description,
                )
            )

    return True


if __name__ == "__main__":
    created = seed(make_engine())
    print("Database seeded." if created else "Already seeded, nothing changed.")
