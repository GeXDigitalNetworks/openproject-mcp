"""Update an existing work package relation."""

from core.base_tool import BaseTool
from mcp.types import TextContent


class UpdateWorkPackageRelationTool(BaseTool):
    """Update an existing work package relation."""

    @property
    def name(self) -> str:
        return "update_work_package_relation"

    @property
    def description(self) -> str:
        return "Update an existing work package relation"

    @property
    def input_schema(self) -> dict:
        return {
            "type": "object",
            "properties": {
                "relation_id": {
                    "type": "integer",
                    "description": "Relation ID",
                },
                "relation_type": {
                    "type": "string",
                    "description": "New relation type (optional)",
                    "enum": [
                        "blocks",
                        "follows",
                        "precedes",
                        "relates",
                        "duplicates",
                        "includes",
                        "requires",
                        "partof",
                    ],
                },
                "lag": {
                    "type": "integer",
                    "description": "Lag in working days (optional, for follows/precedes)",
                },
                "description": {
                    "type": "string",
                    "description": "Optional description of the relation",
                },
            },
            "required": ["relation_id"],
        }

    async def execute(self, arguments: dict) -> list:
        """Execute the tool."""
        relation_id = arguments["relation_id"]

        # Build update data
        data = {}
        if "relation_type" in arguments:
            data["relation_type"] = arguments["relation_type"]
        if "lag" in arguments:
            data["lag"] = arguments["lag"]
        if "description" in arguments:
            data["description"] = arguments["description"]

        result = await self.client.update_work_package_relation(relation_id, data)

        text = f"✅ Relation #{relation_id} updated successfully\n\n"
        text += f"- **From**: Work Package #{result.get('_links', {}).get('from', {}).get('href', '').split('/')[-1]}\n"
        text += f"- **To**: Work Package #{result.get('_links', {}).get('to', {}).get('href', '').split('/')[-1]}\n"
        text += f"- **Type**: {result.get('type', 'N/A')}\n"

        if result.get("lag"):
            text += f"- **Lag**: {result.get('lag')} days\n"

        if result.get("description"):
            text += f"- **Description**: {result.get('description')}\n"

        return [TextContent(type="text", text=text)]
