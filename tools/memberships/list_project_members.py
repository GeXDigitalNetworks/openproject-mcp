"""List all members of a specific project."""

from core.base_tool import BaseTool
from mcp.types import TextContent
from mcp.types import TextContent


class ListProjectMembersTool(BaseTool):
    """List all members of a specific project."""

    @property
    def name(self) -> str:
        return "list_project_members"

    @property
    def description(self) -> str:
        return "List all members of a specific project"

    @property
    def input_schema(self) -> dict:
        return {
            "type": "object",
            "properties": {
                "project_id": {
                    "type": "integer",
                    "description": "Project ID",
                },
            },
            "required": ["project_id"],
        }

    async def execute(self, arguments: dict) -> list:
        """Execute the tool."""
        project_id = arguments["project_id"]

        result = await self.client.get_project_members(project_id)
        memberships = result.get("_embedded", {}).get("elements", [])

        if not memberships:
            return [TextContent(type="text", text=f"No members found for project {project_id}.")]

        text = f"**Project #{project_id} Members ({len(memberships)}):**\n\n"
        
        for membership in memberships:
            # Get principal (user/group) info
            principal_link = membership.get("_links", {}).get("principal", {}).get("title", "")
            
            # Get roles
            roles = membership.get("_links", {}).get("roles", [])
            role_names = [role.get("title", "") for role in roles if role.get("title")]

            text += f"- **{principal_link}**"
            if role_names:
                text += f" | Roles: {', '.join(role_names)}"
            text += "\n"

        return [TextContent(type="text", text=text)]
