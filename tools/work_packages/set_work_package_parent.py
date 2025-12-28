"""
Set a parent for a work package (create parent-child relationship).
"""

import logging
from typing import Any, List

from mcp.types import Tool, TextContent

from core.base_tool import BaseTool
from core.client import OpenProjectClient

logger = logging.getLogger(__name__)


class SetWorkPackageParentTool(BaseTool):
    """Tool for setting work package parent."""

    def get_definition(self) -> Tool:
        """Return the MCP tool definition."""
        return Tool(
            name="set_work_package_parent",
            description="Set a parent for a work package (create parent-child relationship)",
            inputSchema={
                "type": "object",
                "properties": {
                    "work_package_id": {
                        "type": "integer",
                        "description": "Work package ID to become a child"
                    },
                    "parent_id": {
                        "type": "integer",
                        "description": "Work package ID to become the parent"
                    }
                },
                "required": ["work_package_id", "parent_id"]
            }
        )

    async def execute(self, arguments: dict[str, Any]) -> List[TextContent]:
        """Execute the tool."""
        work_package_id = arguments["work_package_id"]
        parent_id = arguments["parent_id"]

        try:
            client = self.client
            result = await client.set_work_package_parent(work_package_id, parent_id)
            
            return [TextContent(
                type="text",
                text=f"✅ Work package #{work_package_id} is now a child of #{parent_id}"
            )]
        except Exception as e:
            logger.error(f"Error setting work package parent: {e}")
            return [TextContent(type="text", text=f"❌ Error: {str(e)}")]


