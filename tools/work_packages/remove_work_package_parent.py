"""
Remove parent relationship from a work package (make it top-level).
"""

import logging
from typing import Any, List

from mcp.types import Tool, TextContent

from core.base_tool import BaseTool
from core.client import OpenProjectClient

logger = logging.getLogger(__name__)


class RemoveWorkPackageParentTool(BaseTool):
    """Tool for removing work package parent."""

    def get_definition(self) -> Tool:
        """Return the MCP tool definition."""
        return Tool(
            name="remove_work_package_parent",
            description="Remove parent relationship from a work package (make it top-level)",
            inputSchema={
                "type": "object",
                "properties": {
                    "work_package_id": {
                        "type": "integer",
                        "description": "Work package ID to remove parent from"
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
            result = await client.remove_work_package_parent(work_package_id)
            
            return [TextContent(
                type="text",
                text=f"✅ Work package #{work_package_id} is now top-level (parent removed)"
            )]
        except Exception as e:
            logger.error(f"Error removing work package parent: {e}")
            return [TextContent(type="text", text=f"❌ Error: {str(e)}")]


