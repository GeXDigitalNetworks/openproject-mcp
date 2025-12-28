"""
Create a relationship between work packages.
"""

import logging
from typing import Any, List

from mcp.types import Tool, TextContent

from core.base_tool import BaseTool
from core.client import OpenProjectClient

logger = logging.getLogger(__name__)


class CreateWorkPackageRelationTool(BaseTool):
    """Tool for creating work package relations."""

    def get_definition(self) -> Tool:
        """Return the MCP tool definition."""
        return Tool(
            name="create_work_package_relation",
            description="Create a relationship between work packages",
            inputSchema={
                "type": "object",
                "properties": {
                    "from_id": {
                        "type": "integer",
                        "description": "Source work package ID"
                    },
                    "to_id": {
                        "type": "integer",
                        "description": "Target work package ID"
                    },
                    "relation_type": {
                        "type": "string",
                        "enum": ["blocks", "follows", "precedes", "relates", "duplicates", "includes", "requires", "partof"],
                        "description": "Relation type"
                    },
                    "lag": {
                        "type": "integer",
                        "description": "Lag in working days (optional, for follows/precedes)"
                    },
                    "description": {
                        "type": "string",
                        "description": "Optional description of the relation"
                    }
                },
                "required": ["from_id", "to_id", "relation_type"]
            }
        )

    async def execute(self, arguments: dict[str, Any]) -> List[TextContent]:
        """Execute the tool."""
        try:
            client = self.client
            result = await client.create_work_package_relation(arguments)
            
            rel_id = result.get("id", "")
            rel_type = result.get("type", "")
            
            return [TextContent(
                type="text",
                text=f"✅ Relation created successfully:\nID: {rel_id}\nType: {rel_type}"
            )]
        except Exception as e:
            logger.error(f"Error creating work package relation: {e}")
            return [TextContent(type="text", text=f"❌ Error: {str(e)}")]


