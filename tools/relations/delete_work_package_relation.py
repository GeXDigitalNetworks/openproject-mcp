"""Delete a work package relation."""

from core.base_tool import BaseTool
from mcp.types import TextContent
from mcp.types import TextContent


class DeleteWorkPackageRelationTool(BaseTool):
    """Delete a work package relation."""

    @property
    def name(self) -> str:
        return "delete_work_package_relation"

    @property
    def description(self) -> str:
        return "Delete a work package relation"

    @property
    def input_schema(self) -> dict:
        return {
            "type": "object",
            "properties": {
                "relation_id": {
                    "type": "integer",
                    "description": "Relation ID",
                },
            },
            "required": ["relation_id"],
        }

    async def execute(self, arguments: dict) -> list:
        """Execute the tool."""
        relation_id = arguments["relation_id"]

        success = await self.client.delete_work_package_relation(relation_id)

        if success:
            return [TextContent(type="text", text=f"✅ Relation #{relation_id} deleted successfully")]
        else:
            return [TextContent(type="text", text=f"❌ Failed to delete relation #{relation_id}")]
