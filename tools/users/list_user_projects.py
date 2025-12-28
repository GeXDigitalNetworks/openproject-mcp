"""List all projects a specific user is assigned to."""

from core.base_tool import BaseTool
from mcp.types import TextContent
from mcp.types import TextContent


class ListUserProjectsTool(BaseTool):
    """List all projects a specific user is assigned to."""

    @property
    def name(self) -> str:
        return "list_user_projects"

    @property
    def description(self) -> str:
        return "List all projects a specific user is assigned to"

    @property
    def input_schema(self) -> dict:
        return {
            "type": "object",
            "properties": {
                "user_id": {
                    "type": "integer",
                    "description": "User ID",
                },
            },
            "required": ["user_id"],
        }

    async def execute(self, arguments: dict) -> list:
        """Execute the tool."""
        user_id = arguments["user_id"]

        result = await self.client.get_user_projects(user_id)
        memberships = result.get("_embedded", {}).get("elements", [])

        if not memberships:
            return [TextContent(type="text", text=f"No projects found for user {user_id}.")]

        # Extract unique projects
        projects_seen = set()
        projects = []
        for membership in memberships:
            project_link = membership.get("_links", {}).get("project", {})
            project_title = project_link.get("title", "")
            project_href = project_link.get("href", "")
            
            if project_href and project_href not in projects_seen:
                projects_seen.add(project_href)
                
                # Get roles for this project
                roles = membership.get("_links", {}).get("roles", [])
                role_names = [role.get("title", "") for role in roles if role.get("title")]
                
                projects.append({
                    "title": project_title,
                    "roles": role_names
                })

        text = f"**User #{user_id} Projects ({len(projects)}):**\n\n"
        
        for project in projects:
            text += f"- **{project['title']}**"
            if project['roles']:
                text += f" | Roles: {', '.join(project['roles'])}"
            text += "\n"

        return [TextContent(type="text", text=text)]
