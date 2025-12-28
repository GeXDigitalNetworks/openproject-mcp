"""Create a new project version/milestone."""

from core.base_tool import BaseTool
from mcp.types import TextContent


class CreateVersionTool(BaseTool):
    """Create a new project version/milestone."""

    @property
    def name(self) -> str:
        return "create_version"

    @property
    def description(self) -> str:
        return "Create a new project version/milestone"

    @property
    def input_schema(self) -> dict:
        return {
            "type": "object",
            "properties": {
                "project_id": {
                    "type": "integer",
                    "description": "Project ID",
                },
                "name": {
                    "type": "string",
                    "description": "Version name",
                },
                "description": {
                    "type": "string",
                    "description": "Version description (optional)",
                },
                "start_date": {
                    "type": "string",
                    "description": "Start date (YYYY-MM-DD format, optional)",
                },
                "end_date": {
                    "type": "string",
                    "description": "End date (YYYY-MM-DD format, optional)",
                },
                "status": {
                    "type": "string",
                    "description": "Version status (open, locked, closed, optional)",
                },
            },
            "required": ["project_id", "name"],
        }

    async def execute(self, arguments: dict) -> list:
        """Execute the tool."""
        project_id = arguments["project_id"]
        data = {"name": arguments["name"]}

        if "description" in arguments:
            data["description"] = arguments["description"]
        if "start_date" in arguments:
            data["start_date"] = arguments["start_date"]
        if "end_date" in arguments:
            data["end_date"] = arguments["end_date"]
        if "status" in arguments:
            data["status"] = arguments["status"]

        result = await self.client.create_version(project_id, data)

        text = "✅ Version/Milestone created successfully:\n\n"
        text += f"- **ID**: #{result.get('id', 'N/A')}\n"
        text += f"- **Name**: {result.get('name', 'N/A')}\n"
        text += f"- **Status**: {result.get('status', 'unknown')}\n"

        start_date = result.get("startDate", "")
        end_date = result.get("endDate", "")
        if start_date:
            text += f"- **Start Date**: {start_date}\n"
        if end_date:
            text += f"- **End Date**: {end_date}\n"

        # Get project info
        project_link = result.get("_links", {}).get("definingProject", {}).get("title", "")
        if project_link:
            text += f"- **Project**: {project_link}\n"

        return [TextContent(type="text", text=text)]
