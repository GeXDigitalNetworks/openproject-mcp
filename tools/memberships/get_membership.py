"""Get detailed information about a specific membership."""

from core.base_tool import BaseTool
from mcp.types import TextContent


class GetMembershipTool(BaseTool):
    """Get detailed information about a specific membership."""

    @property
    def name(self) -> str:
        return "get_membership"

    @property
    def description(self) -> str:
        return "Get detailed information about a specific membership"

    @property
    def input_schema(self) -> dict:
        return {
            "type": "object",
            "properties": {
                "membership_id": {
                    "type": "integer",
                    "description": "Membership ID",
                },
            },
            "required": ["membership_id"],
        }

    async def execute(self, arguments: dict) -> list:
        """Execute the tool."""
        membership_id = arguments["membership_id"]

        result = await self.client.get_membership(membership_id)

        text = f"**Membership #{membership_id} Details:**\n\n"
        
        # Get project info
        project_link = result.get("_links", {}).get("project", {}).get("title", "N/A")
        text += f"- **Project**: {project_link}\n"
        
        # Get principal (user/group) info
        principal_link = result.get("_links", {}).get("principal", {}).get("title", "N/A")
        text += f"- **Principal**: {principal_link}\n"
        
        # Get roles
        roles = result.get("_links", {}).get("roles", [])
        if roles:
            role_names = [role.get("title", "") for role in roles if role.get("title")]
            text += f"- **Roles**: {', '.join(role_names)}\n"
        
        # Get metadata
        text += f"- **Created**: {result.get('createdAt', 'N/A')}\n"
        text += f"- **Updated**: {result.get('updatedAt', 'N/A')}\n"

        return [TextContent(type="text", text=text)]
