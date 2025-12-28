"""Get detailed information about a specific user."""

from core.base_tool import BaseTool
from mcp.types import TextContent


class GetUserTool(BaseTool):
    """Get detailed information about a specific user."""

    @property
    def name(self) -> str:
        return "get_user"

    @property
    def description(self) -> str:
        return "Get detailed information about a specific user"

    @property
    def input_schema(self) -> dict:
        return {
            "type": "object",
            "properties": {
                "user_id": {
                    "type": "integer",
                    "description": "User ID",
                },
            },
            "required": ["user_id"],
        }

    async def execute(self, arguments: dict) -> list:
        """Execute the tool."""
        user_id = arguments["user_id"]

        result = await self.client.get_user(user_id)

        text = f"**User #{user_id} Details:**\n\n"
        text += f"- **Name**: {result.get('name', 'N/A')}\n"
        text += f"- **Email**: {result.get('email', 'N/A')}\n"
        text += f"- **Status**: {result.get('status', 'Unknown')}\n"
        text += f"- **Language**: {result.get('language', 'N/A')}\n"
        text += f"- **Admin**: {'Yes' if result.get('admin') else 'No'}\n"
        text += f"- **Created**: {result.get('createdAt', 'N/A')}\n"
        text += f"- **Updated**: {result.get('updatedAt', 'N/A')}\n"

        return [TextContent(type="text", text=text)]
