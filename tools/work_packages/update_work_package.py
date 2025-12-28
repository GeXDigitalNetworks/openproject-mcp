"""
Update an existing work package including dates.

Issue #5 fix: Handles estimated_time field with duration conversion.
Issue #6 fix: Handles budget field with form validation.
"""

import logging
from typing import Any, List

from mcp.types import Tool, TextContent

from core.base_tool import BaseTool
from core.client import OpenProjectClient

logger = logging.getLogger(__name__)


class UpdateWorkPackageTool(BaseTool):
    """Tool for updating work packages (Issues #5 & #6 fixes preserved)."""

    def get_definition(self) -> Tool:
        """Return the MCP tool definition."""
        return Tool(
            name="update_work_package",
            description="Update an existing work package including dates",
            inputSchema={
                "type": "object",
                "properties": {
                    "work_package_id": {"type": "integer", "description": "Work package ID"},
                    "subject": {"type": "string", "description": "Work package title (optional)"},
                    "description": {"type": "string", "description": "Description (Markdown supported, optional)"},
                    "type_id": {"type": "integer", "description": "Type ID (optional)"},
                    "status_id": {"type": "integer", "description": "Status ID (optional)"},
                    "priority_id": {"type": "integer", "description": "Priority ID (optional)"},
                    "assignee_id": {"type": "integer", "description": "Assignee user ID (optional)"},
                    "percentage_done": {"type": "integer", "description": "Completion percentage (0-100, optional)"},
                    "start_date": {"type": "string", "description": "Start date in ISO 8601 format: YYYY-MM-DD (optional)"},
                    "due_date": {"type": "string", "description": "Due date in ISO 8601 format: YYYY-MM-DD (optional)"},
                    "date": {"type": "string", "description": "Date for milestones in ISO 8601 format: YYYY-MM-DD (optional)"},
                    "estimated_time": {"type": "number", "description": "Estimated time in hours (decimal, e.g., 3.0 for 3 hours, 1.5 for 1.5 hours) (optional)"},
                    "budget_id": {"type": ["integer", "null"], "description": "Budget/Cost Object ID to assign or null to remove (optional)"}
                },
                "required": ["work_package_id"]
            }
        )

    async def execute(self, arguments: dict[str, Any]) -> List[TextContent]:
        """Execute the tool."""
        work_package_id = arguments.pop("work_package_id")

        try:
            client = self.client
            result = await client.update_work_package(work_package_id, arguments)
            
            subject = result.get("subject", "")
            
            return [TextContent(
                type="text",
                text=f"✅ Work package updated successfully:\nID: {work_package_id}\nSubject: {subject}"
            )]
        except Exception as e:
            logger.error(f"Error updating work package: {e}")
            return [TextContent(type="text", text=f"❌ Error: {str(e)}")]


