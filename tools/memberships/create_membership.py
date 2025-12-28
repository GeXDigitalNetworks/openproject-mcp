"""Create a new project membership."""

from core.base_tool import BaseTool
from mcp.types import TextContent


class CreateMembershipTool(BaseTool):
    """Create a new project membership."""

    @property
    def name(self) -> str:
        return "create_membership"

    @property
    def description(self) -> str:
        return "Create a new project membership"

    @property
    def input_schema(self) -> dict:
        return {
            "type": "object",
            "properties": {
                "project_id": {
                    "type": "integer",
                    "description": "Project ID",
                },
                "user_id": {
                    "type": "integer",
                    "description": "User ID (required if group_id not provided)",
                },
                "group_id": {
                    "type": "integer",
                    "description": "Group ID (required if user_id not provided)",
                },
                "role_ids": {
                    "type": "array",
                    "items": {"type": "integer"},
                    "description": "Array of role IDs",
                },
                "role_id": {
                    "type": "integer",
                    "description": "Single role ID (alternative to role_ids)",
                },
                "notification_message": {
                    "type": "string",
                    "description": "Optional notification message",
                },
            },
            "required": ["project_id"],
        }

    async def execute(self, arguments: dict) -> list:
        """Execute the tool."""
        data = {"project_id": arguments["project_id"]}

        if "user_id" in arguments:
            data["user_id"] = arguments["user_id"]
        elif "group_id" in arguments:
            data["group_id"] = arguments["group_id"]

        if "role_ids" in arguments:
            data["role_ids"] = arguments["role_ids"]
        elif "role_id" in arguments:
            data["role_id"] = arguments["role_id"]

        if "notification_message" in arguments:
            data["notification_message"] = arguments["notification_message"]

        result = await self.client.create_membership(data)

        text = "✅ Membership created successfully:\n\n"
        text += f"- **ID**: #{result.get('id', 'N/A')}\n"
        
        # Get project info
        project_link = result.get("_links", {}).get("project", {}).get("title", "")
        if project_link:
            text += f"- **Project**: {project_link}\n"
        
        # Get principal (user/group) info
        principal_link = result.get("_links", {}).get("principal", {}).get("title", "")
        if principal_link:
            text += f"- **Principal**: {principal_link}\n"
        
        # Get roles
        roles = result.get("_links", {}).get("roles", [])
        if roles:
            role_names = [role.get("title", "") for role in roles if role.get("title")]
            text += f"- **Roles**: {', '.join(role_names)}\n"

        return [TextContent(type="text", text=text)]
