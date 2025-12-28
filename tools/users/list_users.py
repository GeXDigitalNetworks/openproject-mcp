"""List all users."""

import json
from core.base_tool import BaseTool
from mcp.types import TextContent
from mcp.types import TextContent


class ListUsersTool(BaseTool):
    """List all users with optional filtering."""

    @property
    def name(self) -> str:
        return "list_users"

    @property
    def description(self) -> str:
        return "List all users"

    @property
    def input_schema(self) -> dict:
        return {
            "type": "object",
            "properties": {
                "active_only": {
                    "type": "boolean",
                    "default": True,
                    "description": "Show only active users",
                },
            },
            "required": [],
        }

    async def execute(self, arguments: dict) -> list:
        """Execute the tool."""
        filters = None
        if arguments.get("active_only", True):
            filters = json.dumps([{"status": {"operator": "=", "values": ["active"]}}])

        result = await self.client.get_users(filters)
        users = result.get("_embedded", {}).get("elements", [])

        if not users:
            return [TextContent(type="text", text="No users found.")]

        text = f"**Users ({len(users)}):**\n\n"
        for user in users:
            user_id = user.get("id", "N/A")
            name = user.get("name", "Unnamed")
            email = user.get("email", "N/A")
            status = user.get("status", "Unknown")
            is_admin = user.get("admin", False)

            text += f"- **{name}** (ID: {user_id})\n"
            text += f"  Email: {email}\n"
            text += f"  Status: {status}\n"
            if is_admin:
                text += "  ✓ Administrator\n"
            text += "\n"

        return [TextContent(type="text", text=text)]
