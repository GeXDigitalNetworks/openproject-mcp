"""
Create a comment on a work package.
"""

import logging
from typing import Any, List

from mcp.types import Tool, TextContent

from core.base_tool import BaseTool
from core.client import OpenProjectClient

logger = logging.getLogger(__name__)


class CreateCommentTool(BaseTool):
    """Tool for creating comments on work packages."""

    def get_definition(self) -> Tool:
        """
        Return the MCP tool definition.

        Returns:
            Tool: MCP tool definition
        """
        return Tool(
            name="create_comment",
            description="Create a comment on a work package",
            inputSchema={
                "type": "object",
                "properties": {
                    "work_package_id": {
                        "type": "integer",
                        "description": "Work package ID"
                    },
                    "comment": {
                        "type": "string",
                        "description": "Comment text"
                    }
                },
                "required": ["work_package_id", "comment"]
            }
        )

    async def execute(self, arguments: dict[str, Any]) -> List[TextContent]:
        """
        Execute the tool.

        Args:
            arguments: Tool arguments containing work_package_id and comment

        Returns:
            List[TextContent]: Result message
        """
        work_package_id = arguments["work_package_id"]
        comment = arguments["comment"]

        try:
            client = self.client
            result = await client.create_comment(work_package_id, comment)
            return [TextContent(
                type="text",
                text=f"✅ Comment created successfully:\nID: {result.get('id')}\nUser: {result.get('_links', {}).get('user', {}).get('title', 'Unknown')}"
            )]
        except Exception as e:
            logger.error(f"Error creating comment: {e}")
            return [TextContent(type="text", text=f"❌ Error: {str(e)}")]


