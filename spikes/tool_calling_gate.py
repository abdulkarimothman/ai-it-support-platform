from langchain_core.tools import tool
from langchain_ollama import ChatOllama


@tool
def get_user_status(user_id: int) -> str:
    """Get the account status (active, locked, disabled) of a user."""
    return ""


@tool
def get_mfa_status(user_id: int) -> str:
    """Check whether multi-factor authentication (MFA) is enabled for a user."""
    return ""


@tool
def get_user_groups(user_id: int) -> str:
    """List the groups a user belongs to."""
    return ""


@tool
def check_service_status(service: str) -> str:
    """Check if a company service (VPN, DNS, Email, WiFi, Printing) is up."""
    return ""


USER_QUESTIONS = [
    ("Is the account of user {} locked?", "get_user_status"),
    ("Does user {} have MFA turned on?", "get_mfa_status"),
    ("Which groups is user {} a member of?", "get_user_groups"),
]

CASES = [
    (question.format(user_id), name, {"user_id": user_id})
    for question, name in USER_QUESTIONS
    for user_id in (8, 9, 10, 11, 12)
] + [
    (f"Is the {service} service working right now?", "check_service_status", {"service": service})
    for service in ("VPN", "DNS", "Email", "WiFi", "Printing")
]

tools = [get_user_status, get_mfa_status, get_user_groups, check_service_status]
llm = ChatOllama(model="llama3.1", temperature=0).bind_tools(tools)


def normalize(args):
    return {key: str(value).lower() for key, value in args.items()}


passed = 0
for question, name, args in CASES:
    calls = llm.invoke(question).tool_calls
    ok = (
        len(calls) == 1
        and calls[0]["name"] == name
        and normalize(calls[0]["args"]) == normalize(args)
    )
    passed += ok
    print("PASS" if ok else "FAIL", question, "" if ok else calls)

print(f"\n{passed}/{len(CASES)} passed ({passed / len(CASES):.0%})")
