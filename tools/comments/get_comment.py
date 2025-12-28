"""
Get comments for a work package.
"""

import logging
from typing import Any, List

from mcp.types import Tool, TextContent

from core.base_tool import BaseTool
from core.client import OpenProjectClient

logger = logging.getLogger(__name__)


class GetCommentTool(BaseTool):
    """Tool for retrieving work package comments."""

    def get_definition(self) -> Tool:
        """
        Return the MCP tool definition.

        Returns:
            Tool: MCP tool definition
        """
        return Tool(
            name="get_comment",
            description="Get comments (comments and changes) for a work package",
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
        """
        Execute the tool.

        Args:
            arguments: Tool arguments containing work_package_id

        Returns:
            List[TextContent]: Comment data
        """
        work_package_id = arguments["work_package_id"]

        try:
            client = self.client
            result = await client.get_comment(work_package_id)
            
            activities = result.get("_embedded", {}).get("elements", [])
            
            if not activities:
                return [TextContent(type="text", text="No comments or activities found for this work package.")]
            
            # Format activities
            formatted = []
            for activity in activities:
                activity_type = activity.get("_type", "Unknown")
                comment_text = activity.get("comment", {}).get("raw", "")
                user = activity.get("_links", {}).get("user", {}).get("title", "Unknown")
                created_at = activity.get("createdAt", "")
                activity_id = activity.get("id", "")
                
                formatted.append(
                    f"Activity ID: {activity_id}\n"
                    f"Type: {activity_type}\n"
                    f"User: {user}\n"
                    f"Created: {created_at}\n"
                    f"Comment: {comment_text}\n"
                )
            
            return [TextContent(
                type="text",
                text=f"Found {len(activities)} activities:\n\n" + "\n---\n".join(formatted)
            )]
        except Exception as e:
            logger.error(f"Error retrieving comments: {e}")
            return [TextContent(type="text", text=f"❌ Error: {str(e)}")]


