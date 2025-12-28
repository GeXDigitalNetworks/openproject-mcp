"""Update an existing membership."""

from core.base_tool import BaseTool
from mcp.types import TextContent


class UpdateMembershipTool(BaseTool):
    """Update an existing membership."""

    @property
    def name(self) -> str:
        return "update_membership"

    @property
    def description(self) -> str:
        return "Update an existing membership"

    @property
    def input_schema(self) -> dict:
        return {
            "type": "object",
            "properties": {
                "membership_id": {
                    "type": "integer",
                    "description": "Membership ID",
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
            "required": ["membership_id"],
        }

    async def execute(self, arguments: dict) -> list:
        """Execute the tool."""
        membership_id = arguments["membership_id"]
        data = {}

        if "role_ids" in arguments:
            data["role_ids"] = arguments["role_ids"]
        elif "role_id" in arguments:
            data["role_id"] = arguments["role_id"]

        if "notification_message" in arguments:
            data["notification_message"] = arguments["notification_message"]

        result = await self.client.update_membership(membership_id, data)

        text = f"✅ Membership #{membership_id} updated successfully:\n\n"
        
        # Get roles
        roles = result.get("_links", {}).get("roles", [])
        if roles:
            role_names = [role.get("title", "") for role in roles if role.get("title")]
            text += f"- **Roles**: {', '.join(role_names)}\n"

        return [TextContent(type="text", text=text)]
