"""List project versions/milestones."""

from core.base_tool import BaseTool
from mcp.types import TextContent
from mcp.types import TextContent


class ListVersionsTool(BaseTool):
    """List project versions/milestones."""

    @property
    def name(self) -> str:
        return "list_versions"

    @property
    def description(self) -> str:
        return "List project versions/milestones"

    @property
    def input_schema(self) -> dict:
        return {
            "type": "object",
            "properties": {
                "project_id": {
                    "type": "integer",
                    "description": "Project ID (optional, for project-specific versions)",
                },
            },
            "required": [],
        }

    async def execute(self, arguments: dict) -> list:
        """Execute the tool."""
        project_id = arguments.get("project_id")

        result = await self.client.get_versions(project_id)
        versions = result.get("_embedded", {}).get("elements", [])

        if not versions:
            project_info = f" for project {project_id}" if project_id else ""
            return [TextContent(type="text", text=f"No versions found{project_info}.")]

        project_info = f" (Project {project_id})" if project_id else ""
        text = f"**Versions/Milestones ({len(versions)}){project_info}:**\n\n"

        for version in versions:
            version_id = version.get("id", "N/A")
            name = version.get("name", "Unnamed")
            status = version.get("status", "unknown")
            start_date = version.get("startDate", "")
            end_date = version.get("endDate", "")

            text += f"- **{name}** (ID: {version_id}) [{status}]\n"
            if start_date:
                text += f"  Start: {start_date}"
            if end_date:
                text += f" | End: {end_date}"
            if start_date or end_date:
                text += "\n"

            # Get project info
            project_link = version.get("_links", {}).get("definingProject", {}).get("title", "")
            if project_link:
                text += f"  Project: {project_link}\n"

            text += "\n"

        return [TextContent(type="text", text=text)]
