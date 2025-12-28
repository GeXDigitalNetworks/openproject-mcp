"""
Get detailed information about a specific work package relation.
"""

import logging
from typing import Any, List

from mcp.types import Tool, TextContent

from core.base_tool import BaseTool
from core.client import OpenProjectClient

logger = logging.getLogger(__name__)


class GetWorkPackageRelationTool(BaseTool):
    """Tool for getting work package relation details."""

    def get_definition(self) -> Tool:
        """Return the MCP tool definition."""
        return Tool(
            name="get_work_package_relation",
            description="Get detailed information about a specific work package relation",
            inputSchema={
                "type": "object",
                "properties": {
                    "relation_id": {
                        "type": "integer",
                        "description": "Relation ID"
                    }
                },
                "required": ["relation_id"]
            }
        )

    async def execute(self, arguments: dict[str, Any]) -> List[TextContent]:
        """Execute the tool."""
        relation_id = arguments["relation_id"]

        try:
            client = self.client
            rel = await client.get_work_package_relation(relation_id)
            
            rel_type = rel.get("type", "Unknown")
            from_title = rel.get("_links", {}).get("from", {}).get("title", "Unknown")
            to_title = rel.get("_links", {}).get("to", {}).get("title", "Unknown")
            description = rel.get("description", "No description")
            
            result = f"""✅ Relation Details:

**ID:** {relation_id}
**Type:** {rel_type}
**From:** {from_title}
**To:** {to_title}
**Description:** {description}
"""
            
            return [TextContent(type="text", text=result)]
        except Exception as e:
            logger.error(f"Error getting work package relation: {e}")
            return [TextContent(type="text", text=f"❌ Error: {str(e)}")]


