"""Create a new time entry."""

from core.base_tool import BaseTool
from mcp.types import TextContent


class CreateTimeEntryTool(BaseTool):
    """Create a new time entry."""

    @property
    def name(self) -> str:
        return "create_time_entry"

    @property
    def description(self) -> str:
        return "Create a new time entry"

    @property
    def input_schema(self) -> dict:
        return {
            "type": "object",
            "properties": {
                "work_package_id": {
                    "type": "integer",
                    "description": "Work package ID",
                },
                "hours": {
                    "type": "number",
                    "description": "Hours spent (e.g., 2.5)",
                },
                "spent_on": {
                    "type": "string",
                    "description": "Date when time was spent (YYYY-MM-DD format)",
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
            "required": ["work_package_id", "hours", "spent_on"],
        }

    async def execute(self, arguments: dict) -> list:
        """Execute the tool."""
        data = {
            "work_package_id": arguments["work_package_id"],
            "hours": arguments["hours"],
            "spent_on": arguments["spent_on"],
        }

        if "comment" in arguments:
            data["comment"] = arguments["comment"]
        if "activity_id" in arguments:
            data["activity_id"] = arguments["activity_id"]

        result = await self.client.create_time_entry(data)

        # Parse hours back
        hours = result.get("hours", "")
        if hours and "PT" in str(hours):
            hours = hours.replace("PT", "").replace("H", "h").replace("M", "m")

        text = "✅ Time entry created successfully:\n\n"
        text += f"- **ID**: #{result.get('id', 'N/A')}\n"
        text += f"- **Hours**: {hours}\n"
        text += f"- **Date**: {result.get('spentOn', 'N/A')}\n"

        # Get work package info
        wp_link = result.get("_links", {}).get("workPackage", {}).get("title", "")
        if wp_link:
            text += f"- **Work Package**: {wp_link}\n"

        return [TextContent(type="text", text=text)]
