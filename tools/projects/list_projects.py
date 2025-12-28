"""
List all OpenProject projects.
"""

import logging
from typing import Any, List

from mcp.types import Tool, TextContent

from core.base_tool import BaseTool
from core.client import OpenProjectClient

logger = logging.getLogger(__name__)


class ListProjectsTool(BaseTool):
    """Tool for listing all projects."""

    def get_definition(self) -> Tool:
        """
        Return the MCP tool definition.

        Returns:
            Tool: MCP tool definition
        """
        return Tool(
            name="list_projects",
            description="List all OpenProject projects",
            inputSchema={
                "type": "object",
                "properties": {
                    "active_only": {
                        "type": "boolean",
                        "default": True,
                        "description": "Show only active projects"
                    }
                },
                "required": []
            }
        )

    async def execute(self, arguments: dict[str, Any]) -> List[TextContent]:
        """
        Execute the tool.

        Args:
            arguments: Tool arguments with optional active_only

        Returns:
            List[TextContent]: Project list
        """
        active_only = arguments.get("active_only", True)

        try:
            client = self.client
            result = await client.get_projects(active_only=active_only)
            
            projects = result.get("_embedded", {}).get("elements", [])
            
            if not projects:
                return [TextContent(type="text", text="No projects found.")]
            
            # Format projects
            formatted = []
            for project in projects:
                project_id = project.get("id", "")
                name = project.get("name", "")
                identifier = project.get("identifier", "")
                active = project.get("active", True)
                status = "Active" if active else "Inactive"
                
                formatted.append(f"ID: {project_id}, Name: {name}, Identifier: {identifier}, Status: {status}")
            
            return [TextContent(
                type="text",
                text=f"Found {len(projects)} projects:\n\n" + "\n".join(formatted)
            )]
        except Exception as e:
            logger.error(f"Error listing projects: {e}")
            return [TextContent(type="text", text=f"❌ Error: {str(e)}")]


