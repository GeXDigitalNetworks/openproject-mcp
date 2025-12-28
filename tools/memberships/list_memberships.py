"""List project memberships."""

from core.base_tool import BaseTool
from mcp.types import TextContent
from mcp.types import TextContent


class ListMembershipsTool(BaseTool):
    """List project memberships with optional filtering."""

    @property
    def name(self) -> str:
        return "list_memberships"

    @property
    def description(self) -> str:
        return "List project memberships"

    @property
    def input_schema(self) -> dict:
        return {
            "type": "object",
            "properties": {
                "project_id": {
                    "type": "integer",
                    "description": "Project ID (optional, for project-specific memberships)",
                },
                "user_id": {
                    "type": "integer",
                    "description": "User ID (optional, for user-specific memberships)",
                },
            },
            "required": [],
        }

    async def execute(self, arguments: dict) -> list:
        """Execute the tool."""
        project_id = arguments.get("project_id")
        user_id = arguments.get("user_id")

        result = await self.client.get_memberships(project_id, user_id)
        memberships = result.get("_embedded", {}).get("elements", [])

        if not memberships:
            filter_info = []
            if project_id:
                filter_info.append(f"project {project_id}")
            if user_id:
                filter_info.append(f"user {user_id}")
            filter_text = f" for {' and '.join(filter_info)}" if filter_info else ""
            return [TextContent(type="text", text=f"No memberships found{filter_text}.")]

        filter_info = []
        if project_id:
            filter_info.append(f"project {project_id}")
        if user_id:
            filter_info.append(f"user {user_id}")
        filter_text = f" ({' and '.join(filter_info)})" if filter_info else ""

        text = f"**Memberships ({len(memberships)}){filter_text}:**\n\n"
        for membership in memberships:
            membership_id = membership.get("id", "N/A")
            
            # Get project info
            project_link = membership.get("_links", {}).get("project", {}).get("title", "")
            
            # Get principal (user/group) info
            principal_link = membership.get("_links", {}).get("principal", {}).get("title", "")
            
            # Get roles
            roles = membership.get("_links", {}).get("roles", [])
            role_names = [role.get("title", "") for role in roles if role.get("title")]

            text += f"- **Membership ID**: {membership_id}\n"
            if project_link:
                text += f"  Project: {project_link}\n"
            if principal_link:
                text += f"  Principal: {principal_link}\n"
            if role_names:
                text += f"  Roles: {', '.join(role_names)}\n"
            text += "\n"

        return [TextContent(type="text", text=text)]
