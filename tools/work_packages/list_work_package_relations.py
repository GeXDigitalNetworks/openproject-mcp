"""
List work package relations with optional filtering.
"""

import logging
from typing import Any, List

from mcp.types import Tool, TextContent

from core.base_tool import BaseTool
from core.client import OpenProjectClient

logger = logging.getLogger(__name__)


class ListWorkPackageRelationsTool(BaseTool):
    """Tool for listing work package relations."""

    def get_definition(self) -> Tool:
        """Return the MCP tool definition."""
        return Tool(
            name="list_work_package_relations",
            description="List work package relations with optional filtering",
            inputSchema={
                "type": "object",
                "properties": {
                    "work_package_id": {
                        "type": "integer",
                        "description": "Filter relations involving this work package ID (optional)"
                    },
                    "relation_type": {
                        "type": "string",
                        "enum": ["blocks", "follows", "precedes", "relates", "duplicates", "includes", "requires", "partof"],
                        "description": "Filter by relation type (optional)"
                    }
                },
                "required": []
            }
        )

    async def execute(self, arguments: dict[str, Any]) -> List[TextContent]:
        """Execute the tool."""
        try:
            client = self.client
            result = await client.list_work_package_relations()
            
            relations = result.get("_embedded", {}).get("elements", [])
            
            if not relations:
                return [TextContent(type="text", text="No work package relations found.")]
            
            formatted = []
            for rel in relations:
                rel_id = rel.get("id", "")
                rel_type = rel.get("type", "Unknown")
                from_id = rel.get("_links", {}).get("from", {}).get("title", "Unknown")
                to_id = rel.get("_links", {}).get("to", {}).get("title", "Unknown")
                
                formatted.append(f"ID: {rel_id}, Type: {rel_type}, From: {from_id}, To: {to_id}")
            
            return [TextContent(
                type="text",
                text=f"Found {len(relations)} relations:\n\n" + "\n".join(formatted)
            )]
        except Exception as e:
            logger.error(f"Error listing work package relations: {e}")
            return [TextContent(type="text", text=f"❌ Error: {str(e)}")]


