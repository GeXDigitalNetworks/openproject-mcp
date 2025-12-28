"""Delete a membership."""

from core.base_tool import BaseTool
from mcp.types import TextContent
from mcp.types import TextContent


class DeleteMembershipTool(BaseTool):
    """Delete a membership."""

    @property
    def name(self) -> str:
        return "delete_membership"

    @property
    def description(self) -> str:
        return "Delete a membership"

    @property
    def input_schema(self) -> dict:
        return {
            "type": "object",
            "properties": {
                "membership_id": {
                    "type": "integer",
                    "description": "Membership ID",
                },
            },
            "required": ["membership_id"],
        }

    async def execute(self, arguments: dict) -> list:
        """Execute the tool."""
        membership_id = arguments["membership_id"]

        success = await self.client.delete_membership(membership_id)

        if success:
            return [TextContent(type="text", text=f"✅ Membership #{membership_id} deleted successfully")]
        else:
            return [TextContent(type="text", text=f"❌ Failed to delete membership #{membership_id}")]
