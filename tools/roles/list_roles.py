"""List all available roles."""

from core.base_tool import BaseTool
from mcp.types import TextContent
from mcp.types import TextContent


class ListRolesTool(BaseTool):
    """List all available roles."""

    @property
    def name(self) -> str:
        return "list_roles"

    @property
    def description(self) -> str:
        return "List all available roles"

    @property
    def input_schema(self) -> dict:
        return {
            "type": "object",
            "properties": {},
            "required": [],
        }

    async def execute(self, arguments: dict) -> list:
        """Execute the tool."""
        result = await self.client.get_roles()
        roles = result.get("_embedded", {}).get("elements", [])

        if not roles:
            return [TextContent(type="text", text="No roles found.")]

        text = f"**Available Roles ({len(roles)}):**\n\n"
        for role in roles:
            role_id = role.get("id", "N/A")
            name = role.get("name", "Unnamed")
            position = role.get("position", "N/A")

            text += f"- **{name}** (ID: {role_id}) | Position: {position}\n"

        return [TextContent(type="text", text=text)]
