"""Get detailed information about a specific role."""

from core.base_tool import BaseTool
from mcp.types import TextContent


class GetRoleTool(BaseTool):
    """Get detailed information about a specific role."""

    @property
    def name(self) -> str:
        return "get_role"

    @property
    def description(self) -> str:
        return "Get detailed information about a specific role"

    @property
    def input_schema(self) -> dict:
        return {
            "type": "object",
            "properties": {
                "role_id": {
                    "type": "integer",
                    "description": "Role ID",
                },
            },
            "required": ["role_id"],
        }

    async def execute(self, arguments: dict) -> list:
        """Execute the tool."""
        role_id = arguments["role_id"]

        result = await self.client.get_role(role_id)

        text = f"**Role #{role_id} Details:**\n\n"
        text += f"- **Name**: {result.get('name', 'N/A')}\n"
        text += f"- **Position**: {result.get('position', 'N/A')}\n"
        text += f"- **Created**: {result.get('createdAt', 'N/A')}\n"
        text += f"- **Updated**: {result.get('updatedAt', 'N/A')}\n"

        return [TextContent(type="text", text=text)]
