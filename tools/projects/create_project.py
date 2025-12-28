"""
Create a new OpenProject project.
"""

import logging
from typing import Any, List

from mcp.types import Tool, TextContent

from core.base_tool import BaseTool
from core.client import OpenProjectClient

logger = logging.getLogger(__name__)


class CreateProjectTool(BaseTool):
    """Tool for creating projects."""

    def get_definition(self) -> Tool:
        """
        Return the MCP tool definition.

        Returns:
            Tool: MCP tool definition
        """
        return Tool(
            name="create_project",
            description="Create a new project",
            inputSchema={
                "type": "object",
                "properties": {
                    "name": {
                        "type": "string",
                        "description": "Project name"
                    },
                    "identifier": {
                        "type": "string",
                        "description": "Project identifier (unique)"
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
                "required": ["name", "identifier"]
            }
        )

    async def execute(self, arguments: dict[str, Any]) -> List[TextContent]:
        """
        Execute the tool.

        Args:
            arguments: Tool arguments containing project data

        Returns:
            List[TextContent]: Result message
        """
        try:
            client = self.client
            result = await client.create_project(arguments)
            
            project_id = result.get("id", "")
            name = result.get("name", "")
            identifier = result.get("identifier", "")
            
            return [TextContent(
                type="text",
                text=f"✅ Project created successfully:\nID: {project_id}\nName: {name}\nIdentifier: {identifier}"
            )]
        except Exception as e:
            logger.error(f"Error creating project: {e}")
            return [TextContent(type="text", text=f"❌ Error: {str(e)}")]


