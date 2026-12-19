from mcp.server.fastmcp import FastMCP

mcp = FastMCP("spike")


@mcp.tool()
def get_user_status(username: str) -> str:
    """Return the account status of a TechCorp user."""
    return f"{username}: account active, MFA enabled"


if __name__ == "__main__":
    mcp.run(transport="stdio")
