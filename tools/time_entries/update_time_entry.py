"""Update an existing time entry."""

from core.base_tool import BaseTool
from mcp.types import TextContent


class UpdateTimeEntryTool(BaseTool):
    """Update an existing time entry."""

    @property
    def name(self) -> str:
        return "update_time_entry"

    @property
    def description(self) -> str:
        return "Update an existing time entry"

    @property
    def input_schema(self) -> dict:
        return {
            "type": "object",
            "properties": {
                "time_entry_id": {
                    "type": "integer",
                    "description": "Time entry ID",
                },
                "hours": {
                    "type": "number",
                    "description": "Hours spent (e.g., 2.5, optional)",
                },
                "spent_on": {
                    "type": "string",
                    "description": "Date when time was spent (YYYY-MM-DD format, optional)",
                },
                "comment": {
                    "type": "string",
                    "description": "Comment/description (optional)",
                },
                "activity_id": {
                    "type": "integer",
                    "description": "Activity ID (optional)",
                },
            },
            "required": ["time_entry_id"],
        }

    async def execute(self, arguments: dict) -> list:
        """Execute the tool."""
        time_entry_id = arguments["time_entry_id"]
        data = {}

        if "hours" in arguments:
            data["hours"] = arguments["hours"]
        if "spent_on" in arguments:
            data["spent_on"] = arguments["spent_on"]
        if "comment" in arguments:
            data["comment"] = arguments["comment"]
        if "activity_id" in arguments:
            data["activity_id"] = arguments["activity_id"]

        result = await self.client.update_time_entry(time_entry_id, data)

        # Parse hours back
        hours = result.get("hours", "")
        if hours and "PT" in str(hours):
            hours = hours.replace("PT", "").replace("H", "h").replace("M", "m")

        text = f"✅ Time entry #{time_entry_id} updated successfully:\n\n"
        text += f"- **Hours**: {hours}\n"
        text += f"- **Date**: {result.get('spentOn', 'N/A')}\n"

        # Get work package info
        wp_link = result.get("_links", {}).get("workPackage", {}).get("title", "")
        if wp_link:
            text += f"- **Work Package**: {wp_link}\n"

        return [TextContent(type="text", text=text)]
