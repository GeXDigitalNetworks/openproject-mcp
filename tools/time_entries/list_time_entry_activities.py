"""List available time entry activities."""

from core.base_tool import BaseTool
from mcp.types import TextContent
from mcp.types import TextContent


class ListTimeEntryActivitiesTool(BaseTool):
    """List available time entry activities."""

    @property
    def name(self) -> str:
        return "list_time_entry_activities"

    @property
    def description(self) -> str:
        return "List available time entry activities"

    @property
    def input_schema(self) -> dict:
        return {
            "type": "object",
            "properties": {},
            "required": [],
        }

    async def execute(self, arguments: dict) -> list:
        """Execute the tool."""
        try:
            result = await self.client.get_time_entry_activities()
            activities = result.get("_embedded", {}).get("elements", [])

            if not activities:
                return [TextContent(type="text", text="No time entry activities found.")]

            text = f"**Available Time Entry Activities ({len(activities)}):**\n\n"
            for activity in activities:
                activity_id = activity.get("id", "N/A")
                name = activity.get("name", "Unnamed")
                is_default = activity.get("default", False)
                position = activity.get("position", "N/A")

                text += f"- **{name}** (ID: {activity_id})"
                if is_default:
                    text += " ✓ Default"
                text += f" | Position: {position}\n"

            return [TextContent(type="text", text=text)]
        except Exception as e:
            error_msg = str(e)
            
            # Handle 404 errors gracefully - API endpoint may not exist in this version
            if "404" in error_msg or "NotFound" in error_msg:
                return [TextContent(
                    type="text",
                    text="⚠️ **Time Entry Activities API not available**\n\n"
                         "The time entry activities endpoint is not available in this "
                         "OpenProject version. Time entry activities may need to be:\n"
                         "- Configured through the OpenProject admin interface\n"
                         "- Managed in the Work > Time tracking section\n"
                         "- Set up in Administration > Enumerations > Activities\n\n"
                         "Common activities include: Development, Testing, Meeting, "
                         "Documentation, Support, and Research.\n\n"
                         "To create time entries, you can use activity IDs directly if known, "
                         "or configure them through the web interface first."
                )]
            
            # For other errors, return the original error message
            return [TextContent(type="text", text=f"❌ Error: {error_msg}")]
