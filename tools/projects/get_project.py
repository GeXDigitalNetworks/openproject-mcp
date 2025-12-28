"""
Get detailed information about a specific project.

Issue #3 fix: Includes parent and ancestors hierarchy.
"""

import logging
from typing import Any, List

from mcp.types import Tool, TextContent

from core.base_tool import BaseTool
from core.client import OpenProjectClient

logger = logging.getLogger(__name__)


class GetProjectTool(BaseTool):
    """Tool for getting project details (Issue #3 fix preserved)."""

    def get_definition(self) -> Tool:
        """
        Return the MCP tool definition.

        Returns:
            Tool: MCP tool definition
        """
        return Tool(
            name="get_project",
            description="Get detailed information about a specific project",
            inputSchema={
                "type": "object",
                "properties": {
                    "project_id": {
                        "type": "integer",
                        "description": "Project ID"
                    }
                },
                "required": ["project_id"]
            }
        )

    async def execute(self, arguments: dict[str, Any]) -> List[TextContent]:
        """
        Execute the tool.

        Args:
            arguments: Tool arguments containing project_id

        Returns:
            List[TextContent]: Project details
        """
        project_id = arguments["project_id"]

        try:
            client = self.client
            project = await client.get_project(project_id)
            
            # Format project details
            name = project.get("name", "")
            identifier = project.get("identifier", "")
            description = project.get("description", {}).get("raw", "No description")
            active = project.get("active", True)
            status = "Active" if active else "Inactive"
            
            # Parent info (Issue #3 fix)
            parent = project.get("parent")
            parent_info = f"Parent: {parent['name']} (ID: {parent['id']})" if parent else "Parent: None (top-level project)"
            
            # Ancestors info (Issue #3 fix)
            ancestors = project.get("ancestors", [])
            ancestors_info = "Ancestors: None"
            if ancestors:
                ancestor_names = [f"{a['name']} (ID: {a['id']})" for a in ancestors]
                ancestors_info = f"Ancestors: {' > '.join(ancestor_names)}"
            
            result = f"""✅ Project Details:

**ID:** {project_id}
**Name:** {name}
**Identifier:** {identifier}
**Status:** {status}
**Description:** {description}

**Hierarchy:**
{parent_info}
{ancestors_info}
"""
            
            return [TextContent(type="text", text=result)]
        except Exception as e:
            logger.error(f"Error getting project: {e}")
            return [TextContent(type="text", text=f"❌ Error: {str(e)}")]


