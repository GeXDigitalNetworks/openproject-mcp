"""Delete a time entry."""

from core.base_tool import BaseTool
from mcp.types import TextContent
from mcp.types import TextContent


class DeleteTimeEntryTool(BaseTool):
    """Delete a time entry."""

    @property
    def name(self) -> str:
        return "delete_time_entry"

    @property
    def description(self) -> str:
        return "Delete a time entry"

    @property
    def input_schema(self) -> dict:
        return {
            "type": "object",
            "properties": {
                "time_entry_id": {
                    "type": "integer",
                    "description": "Time entry ID",
                },
            },
            "required": ["time_entry_id"],
        }

    async def execute(self, arguments: dict) -> list:
        """Execute the tool."""
        time_entry_id = arguments["time_entry_id"]

        success = await self.client.delete_time_entry(time_entry_id)

        if success:
            return [TextContent(type="text", text=f"✅ Time entry #{time_entry_id} deleted successfully")]
        else:
            return [TextContent(type="text", text=f"❌ Failed to delete time entry #{time_entry_id}")]
