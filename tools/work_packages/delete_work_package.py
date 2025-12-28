"""
Delete a work package.
"""

import logging
from typing import Any, List

from mcp.types import Tool, TextContent

from core.base_tool import BaseTool
from core.client import OpenProjectClient

logger = logging.getLogger(__name__)


class DeleteWorkPackageTool(BaseTool):
    """Tool for deleting work packages."""

    def get_definition(self) -> Tool:
        """Return the MCP tool definition."""
        return Tool(
            name="delete_work_package",
            description="Delete a work package",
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
            await client.delete_work_package(work_package_id)
            
            return [TextContent(
                type="text",
                text=f"✅ Work package #{work_package_id} deleted successfully"
            )]
        except Exception as e:
            logger.error(f"Error deleting work package: {e}")
            return [TextContent(type="text", text=f"❌ Error: {str(e)}")]


