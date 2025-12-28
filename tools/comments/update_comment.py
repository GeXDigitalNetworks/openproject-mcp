"""
Update a comment on a work package.

IMPORTANT: This tool preserves the Issue #7 fix - uses direct string payload
with lockVersion instead of nested "raw" structure.
"""

import logging
from typing import Any, List

from mcp.types import Tool, TextContent

from core.base_tool import BaseTool
from core.client import OpenProjectClient

logger = logging.getLogger(__name__)


class UpdateCommentTool(BaseTool):
    """Tool for updating work package comments (Issue #7 fix preserved)."""

    def get_definition(self) -> Tool:
        """
        Return the MCP tool definition.

        Returns:
            Tool: MCP tool definition
        """
        return Tool(
            name="update_comment",
            description="Update a comment",
            inputSchema={
                "type": "object",
                "properties": {
                    "comment_id": {
                        "type": "integer",
                        "description": "Comment ID"
                    },
                    "comment": {
                        "type": "string",
                        "description": "New comment text"
                    }
                },
                "required": ["comment_id", "comment"]
            }
        )

    async def execute(self, arguments: dict[str, Any]) -> List[TextContent]:
        """
        Execute the tool.

        Args:
            arguments: Tool arguments containing comment_id and comment

        Returns:
            List[TextContent]: Result message
        """
        comment_id = arguments["comment_id"]
        comment = arguments["comment"]

        try:
            client = self.client
            result = await client.update_comment(comment_id, comment)
            return [TextContent(
                type="text",
                text=f"✅ Comment updated successfully:\nID: {result.get('id')}\nType: {result.get('_type', 'Unknown')}"
            )]
        except Exception as e:
            logger.error(f"Error updating comment: {e}")
            return [TextContent(type="text", text=f"❌ Error: {str(e)}")]


