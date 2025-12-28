"""
List all child work packages of a parent.
"""

import logging
from typing import Any, List

from mcp.types import Tool, TextContent

from core.base_tool import BaseTool
from core.client import OpenProjectClient

logger = logging.getLogger(__name__)


class ListWorkPackageChildrenTool(BaseTool):
    """Tool for listing work package children."""

    def get_definition(self) -> Tool:
        """Return the MCP tool definition."""
        return Tool(
            name="list_work_package_children",
            description="List all child work packages of a parent",
            inputSchema={
                "type": "object",
                "properties": {
                    "parent_id": {
                        "type": "integer",
                        "description": "Parent work package ID"
                    },
                    "include_descendants": {
                        "type": "boolean",
                        "default": False,
                        "description": "Include grandchildren and all descendants (default: false)"
                    }
                },
                "required": ["parent_id"]
            }
        )

    async def execute(self, arguments: dict[str, Any]) -> List[TextContent]:
        """Execute the tool."""
        parent_id = arguments["parent_id"]
        include_descendants = arguments.get("include_descendants", False)

        try:
            client = self.client
            result = await client.list_work_package_children(parent_id, include_descendants)
            
            children = result.get("_embedded", {}).get("elements", [])
            
            if not children:
                return [TextContent(type="text", text=f"No child work packages found for #{parent_id}.")]
            
            formatted = []
            for wp in children:
                wp_id = wp.get("id", "")
                subject = wp.get("subject", "")
                
                formatted.append(f"ID: {wp_id}, Subject: {subject}")
            
            return [TextContent(
                type="text",
                text=f"Found {len(children)} child work packages:\n\n" + "\n".join(formatted)
            )]
        except Exception as e:
            logger.error(f"Error listing work package children: {e}")
            return [TextContent(type="text", text=f"❌ Error: {str(e)}")]


