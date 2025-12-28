"""
List available budgets/cost objects.
"""

import logging
from typing import Any, List

from mcp.types import Tool, TextContent

from core.base_tool import BaseTool
from core.client import OpenProjectClient

logger = logging.getLogger(__name__)


class ListBudgetsTool(BaseTool):
    """Tool for listing budgets (cost objects)."""

    def get_definition(self) -> Tool:
        """
        Return the MCP tool definition.

        Returns:
            Tool: MCP tool definition
        """
        return Tool(
            name="list_budgets",
            description="List available budgets/cost objects",
            inputSchema={
                "type": "object",
                "properties": {
                    "project_id": {
                        "type": "integer",
                        "description": "Project ID (optional, to filter budgets by project)"
                    }
                },
                "required": []
            }
        )

    async def execute(self, arguments: dict[str, Any]) -> List[TextContent]:
        """
        Execute the tool.

        Args:
            arguments: Tool arguments with optional project_id

        Returns:
            List[TextContent]: Budget list
        """
        project_id = arguments.get("project_id")

        try:
            client = self.client
            result = await client.get_budgets(project_id)
            
            budgets = result.get("_embedded", {}).get("elements", [])
            
            if not budgets:
                return [TextContent(type="text", text="No budgets found.")]
            
            # Format budgets
            formatted = []
            for budget in budgets:
                budget_id = budget.get("id", "")
                subject = budget.get("subject", "")
                project_name = budget.get("_links", {}).get("project", {}).get("title", "Unknown")
                
                formatted.append(f"ID: {budget_id}, Subject: {subject}, Project: {project_name}")
            
            return [TextContent(
                type="text",
                text=f"Found {len(budgets)} budgets:\n\n" + "\n".join(formatted)
            )]
        except Exception as e:
            error_msg = str(e)
            logger.error(f"Error listing budgets: {e}")
            
            # Handle 404 errors gracefully - Budget module may not be enabled
            if "404" in error_msg or "NotFound" in error_msg:
                return [TextContent(
                    type="text",
                    text="⚠️ **Budget/Cost Object feature not available**\n\n"
                         "The Budget (Cost Object) module is not enabled or not available "
                         "in this OpenProject instance. This feature may require:\n"
                         "- A specific OpenProject edition (Enterprise/Cloud)\n"
                         "- The Cost module plugin to be installed\n"
                         "- Administrative configuration\n\n"
                         "Please contact your OpenProject administrator to enable this feature, "
                         "or manage budgets through the OpenProject web interface."
                )]
            
            # For other errors, return the original error message
            return [TextContent(type="text", text=f"❌ Error: {error_msg}")]


