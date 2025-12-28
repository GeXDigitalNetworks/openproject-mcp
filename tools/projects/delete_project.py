"""
Delete an OpenProject project.
"""

import logging
from typing import Any, List

from mcp.types import Tool, TextContent

from core.base_tool import BaseTool
from core.client import OpenProjectClient

logger = logging.getLogger(__name__)


class DeleteProjectTool(BaseTool):
    """Tool for deleting projects."""

    def get_definition(self) -> Tool:
        """
        Return the MCP tool definition.

        Returns:
            Tool: MCP tool definition
        """
        return Tool(
            name="delete_project",
            description="Delete a project",
            inputSchema={
                "type": "object",
                "properties": {
                    "project_id": {
                        "type": "integer",
                        "description": "Project ID"
                    }
                },
                "required": ["project_id"]
            }
        )

    async def execute(self, arguments: dict[str, Any]) -> List[TextContent]:
        """
        Execute the tool.

        Args:
            arguments: Tool arguments containing project_id

        Returns:
            List[TextContent]: Result message
        """
        project_id = arguments["project_id"]

        try:
            client = self.client
            await client.delete_project(project_id)
            
            return [TextContent(
                type="text",
                text=f"✅ Project #{project_id} deleted successfully"
            )]
        except Exception as e:
            logger.error(f"Error deleting project: {e}")
            return [TextContent(type="text", text=f"❌ Error: {str(e)}")]


