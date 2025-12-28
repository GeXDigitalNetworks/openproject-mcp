"""
Get detailed information about a specific work package.
"""

import logging
from typing import Any, List

from mcp.types import Tool, TextContent

from core.base_tool import BaseTool
from core.client import OpenProjectClient

logger = logging.getLogger(__name__)


class GetWorkPackageTool(BaseTool):
    """Tool for getting work package details."""

    def get_definition(self) -> Tool:
        """Return the MCP tool definition."""
        return Tool(
            name="get_work_package",
            description="Get detailed information about a specific work package",
            inputSchema={
                "type": "object",
                "properties": {
                    "work_package_id": {
                        "type": "integer",
                        "description": "Work package ID"
                    }
                },
                "required": ["work_package_id"]
            }
        )

    async def execute(self, arguments: dict[str, Any]) -> List[TextContent]:
        """Execute the tool."""
        work_package_id = arguments["work_package_id"]

        try:
            client = self.client
            wp = await client.get_work_package(work_package_id)
            
            subject = wp.get("subject", "")
            description = wp.get("description", {}).get("raw", "No description")
            wp_type = wp.get("_links", {}).get("type", {}).get("title", "Unknown")
            status = wp.get("_links", {}).get("status", {}).get("title", "Unknown")
            priority = wp.get("_links", {}).get("priority", {}).get("title", "Normal")
            assignee = wp.get("_links", {}).get("assignee", {}).get("title", "Unassigned")
            progress = wp.get("percentageDone", 0)
            estimated_time = wp.get("estimated_time", "Not set")
            budget = wp.get("budget", "Not set")
            
            result = f"""✅ Work Package Details:

**ID:** {work_package_id}
**Subject:** {subject}
**Type:** {wp_type}
**Status:** {status}
**Priority:** {priority}
**Assignee:** {assignee}
**Progress:** {progress}%
**Estimated Time:** {estimated_time} hours
**Budget:** {budget}
**Description:** {description}
"""
            
            return [TextContent(type="text", text=result)]
        except Exception as e:
            logger.error(f"Error getting work package: {e}")
            return [TextContent(type="text", text=f"❌ Error: {str(e)}")]


