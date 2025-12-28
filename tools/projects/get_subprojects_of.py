"""
Retrieve all direct subprojects of a parent project.

Issue #4 fix: Uses parent filter to discover subprojects.
"""

import logging
from typing import Any, List

from mcp.types import Tool, TextContent

from core.base_tool import BaseTool
from core.client import OpenProjectClient

logger = logging.getLogger(__name__)


class GetSubprojectsOfTool(BaseTool):
    """Tool for getting subprojects (Issue #4 fix preserved)."""

    def get_definition(self) -> Tool:
        """
        Return the MCP tool definition.

        Returns:
            Tool: MCP tool definition
        """
        return Tool(
            name="get_subprojects_of",
            description="Retrieve all direct subprojects (children) of a parent project",
            inputSchema={
                "type": "object",
                "properties": {
                    "parent_project_id": {
                        "type": "integer",
                        "description": "Parent project ID to get subprojects from"
                    }
                },
                "required": ["parent_project_id"]
            }
        )

    async def execute(self, arguments: dict[str, Any]) -> List[TextContent]:
        """
        Execute the tool.

        Args:
            arguments: Tool arguments containing parent_project_id

        Returns:
            List[TextContent]: Subprojects list
        """
        parent_project_id = arguments["parent_project_id"]

        try:
            client = self.client
            result = await client.get_subprojects_of(parent_project_id)
            
            subprojects = result.get("_embedded", {}).get("elements", [])
            
            if not subprojects:
                return [TextContent(type="text", text=f"No subprojects found for project #{parent_project_id}.")]
            
            # Format subprojects
            formatted = []
            for project in subprojects:
                project_id = project.get("id", "")
                name = project.get("name", "")
                identifier = project.get("identifier", "")
                
                formatted.append(f"ID: {project_id}, Name: {name}, Identifier: {identifier}")
            
            return [TextContent(
                type="text",
                text=f"Found {len(subprojects)} subprojects of project #{parent_project_id}:\n\n" + "\n".join(formatted)
            )]
        except Exception as e:
            logger.error(f"Error getting subprojects: {e}")
            return [TextContent(type="text", text=f"❌ Error: {str(e)}")]


