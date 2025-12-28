"""List time entries."""

import json
from core.base_tool import BaseTool
from mcp.types import TextContent
from mcp.types import TextContent


class ListTimeEntriesTool(BaseTool):
    """List time entries with optional filtering."""

    @property
    def name(self) -> str:
        return "list_time_entries"

    @property
    def description(self) -> str:
        return "List time entries"

    @property
    def input_schema(self) -> dict:
        return {
            "type": "object",
            "properties": {
                "work_package_id": {
                    "type": "integer",
                    "description": "Work package ID (optional, for work package-specific time entries)",
                },
                "user_id": {
                    "type": "integer",
                    "description": "User ID (optional, for user-specific time entries)",
                },
            },
            "required": [],
        }

    async def execute(self, arguments: dict) -> list:
        """Execute the tool."""
        work_package_id = arguments.get("work_package_id")
        user_id = arguments.get("user_id")

        # Build filters if needed
        # Note: OpenProject API may not support workPackage filter for time entries
        # We'll retrieve all time entries and filter client-side if needed
        filters = None
        if user_id:
            filter_list = []
            filter_list.append({"user": {"operator": "=", "values": [str(user_id)]}})
            filters = json.dumps(filter_list)

        result = await self.client.get_time_entries(filters)
        time_entries = result.get("_embedded", {}).get("elements", [])

        # Client-side filter by work package if specified (API doesn't support this filter)
        if work_package_id:
            time_entries = [
                te for te in time_entries
                if te.get("_links", {}).get("workPackage", {}).get("href", "").endswith(f"/{work_package_id}")
            ]

        if not time_entries:
            filter_info = []
            if work_package_id:
                filter_info.append(f"work package {work_package_id}")
            if user_id:
                filter_info.append(f"user {user_id}")
            filter_text = f" for {' and '.join(filter_info)}" if filter_info else ""
            return [TextContent(type="text", text=f"No time entries found{filter_text}.")]

        filter_info = []
        if work_package_id:
            filter_info.append(f"work package {work_package_id}")
        if user_id:
            filter_info.append(f"user {user_id}")
        filter_text = f" ({' and '.join(filter_info)})" if filter_info else ""

        text = f"**Time Entries ({len(time_entries)}){filter_text}:**\n\n"
        for te in time_entries:
            te_id = te.get("id", "N/A")
            hours = te.get("hours", "")
            # Parse PT format: PT1H30M -> 1.5h
            if hours and "PT" in str(hours):
                hours = hours.replace("PT", "").replace("H", "h").replace("M", "m")
            spent_on = te.get("spentOn", "N/A")
            comment = te.get("comment", {})
            if isinstance(comment, dict):
                comment_text = comment.get("raw", "")
            else:
                comment_text = str(comment) if comment else ""

            # Get work package info
            wp_link = te.get("_links", {}).get("workPackage", {}).get("title", "")
            user_link = te.get("_links", {}).get("user", {}).get("title", "")

            text += f"- **#{te_id}**: {hours} on {spent_on}\n"
            if wp_link:
                text += f"  Work Package: {wp_link}\n"
            if user_link:
                text += f"  User: {user_link}\n"
            if comment_text:
                text += f"  Comment: {comment_text[:100]}\n"
            text += "\n"

        return [TextContent(type="text", text=text)]
