"""
Create a new work package with optional date fields.

Issue #5 fix: Handles estimated_time field with duration conversion.
Issue #6 fix: Handles budget field with form validation.
"""

import logging
from typing import Any, List

from mcp.types import Tool, TextContent

from core.base_tool import BaseTool
from core.client import OpenProjectClient

logger = logging.getLogger(__name__)


class CreateWorkPackageTool(BaseTool):
    """Tool for creating work packages (Issues #5 & #6 fixes preserved)."""

    def get_definition(self) -> Tool:
        """Return the MCP tool definition."""
        return Tool(
            name="create_work_package",
            description="Create a new work package with optional date fields",
            inputSchema={
                "type": "object",
                "properties": {
                    "project_id": {"type": "integer", "description": "Project ID"},
                    "subject": {"type": "string", "description": "Work package title"},
                    "type_id": {"type": "integer", "description": "Type ID (e.g., 1 for Task, 2 for Bug)"},
                    "description": {"type": "string", "description": "Description (Markdown supported)"},
                    "assignee_id": {"type": "integer", "description": "Assignee user ID (optional)"},
                    "priority_id": {"type": "integer", "description": "Priority ID (optional)"},
                    "start_date": {"type": "string", "description": "Start date in ISO 8601 format: YYYY-MM-DD (optional)"},
                    "due_date": {"type": "string", "description": "Due date in ISO 8601 format: YYYY-MM-DD (optional)"},
                    "date": {"type": "string", "description": "Date for milestones in ISO 8601 format: YYYY-MM-DD (optional)"},
                    "estimated_time": {"type": "number", "description": "Estimated time in hours (decimal, e.g., 3.0 for 3 hours, 1.5 for 1.5 hours) (optional)"},
                    "budget_id": {"type": "integer", "description": "Budget/Cost Object ID to assign (optional)"}
                },
                "required": ["project_id", "subject", "type_id"]
            }
        )

    async def execute(self, arguments: dict[str, Any]) -> List[TextContent]:
        """Execute the tool."""
        try:
            client = self.client
            result = await client.create_work_package(arguments)
            
            wp_id = result.get("id", "")
            subject = result.get("subject", "")
            
            return [TextContent(
                type="text",
                text=f"✅ Work package created successfully:\nID: {wp_id}\nSubject: {subject}"
            )]
        except Exception as e:
            logger.error(f"Error creating work package: {e}")
            return [TextContent(type="text", text=f"❌ Error: {str(e)}")]


