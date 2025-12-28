"""
Update an existing OpenProject project.
"""

import logging
from typing import Any, List

from mcp.types import Tool, TextContent

from core.base_tool import BaseTool
from core.client import OpenProjectClient

logger = logging.getLogger(__name__)


class UpdateProjectTool(BaseTool):
    """Tool for updating projects."""

    def get_definition(self) -> Tool:
        """
        Return the MCP tool definition.

        Returns:
            Tool: MCP tool definition
        """
        return Tool(
            name="update_project",
            description="Update an existing project",
            inputSchema={
                "type": "object",
                "properties": {
                    "project_id": {
                        "type": "integer",
                        "description": "Project ID"
                    },
                    "name": {
                        "type": "string",
                        "description": "Project name (optional)"
                    },
                    "identifier": {
                        "type": "string",
                        "description": "Project identifier (optional)"
                    },
                    "description": {
                        "type": "string",
                        "description": "Project description (optional)"
                    },
                    "parent_id": {
                        "type": "integer",
                        "description": "Parent project ID (optional)"
                    },
                    "public": {
                        "type": "boolean",
                        "description": "Whether the project is public (optional)"
                    },
                    "status": {
                        "type": "string",
                        "description": "Project status (optional)"
                    }
                },
                "required": ["project_id"]
            }
        )

    async def execute(self, arguments: dict[str, Any]) -> List[TextContent]:
        """
        Execute the tool.

        Args:
            arguments: Tool arguments containing project_id and update data

        Returns:
            List[TextContent]: Result message
        """
        project_id = arguments.pop("project_id")

        try:
            client = self.client
            result = await client.update_project(project_id, arguments)
            
            name = result.get("name", "")
            identifier = result.get("identifier", "")
            
            return [TextContent(
                type="text",
                text=f"✅ Project updated successfully:\nID: {project_id}\nName: {name}\nIdentifier: {identifier}"
            )]
        except Exception as e:
            logger.error(f"Error updating project: {e}")
            return [TextContent(type="text", text=f"❌ Error: {str(e)}")]


