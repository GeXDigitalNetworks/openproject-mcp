"""List Types Tool"""

import logging
from typing import Dict, List

from mcp.types import Tool, TextContent
from core.base_tool import BaseTool

logger = logging.getLogger(__name__)


class ListTypesTool(BaseTool):
    """Tool to list available work package types"""
    
    def get_definition(self) -> Tool:
        return Tool(
            name="list_types",
            description="List available work package types",
            inputSchema={
                "type": "object",
                "properties": {
                    "project_id": {
                        "type": "integer",
                        "description": "Project ID (optional, for project-specific types)",
                    }
                },
            },
        )
    
    async def execute(self, arguments: Dict) -> List[TextContent]:
        try:
            project_id = arguments.get("project_id")
            result = await self.client.get_types(project_id)
            
            types = result.get("_embedded", {}).get("elements", [])
            
            if not types:
                text = "No work package types found."
            else:
                text = f"**Available Work Package Types** ({len(types)} total):\n\n"
                for wtype in types:
                    text += f"- **{wtype.get('name', 'Unknown')}** (ID: {wtype.get('id', 'N/A')})\n"
                    if wtype.get("description"):
                        text += f"  - Description: {wtype['description']}\n"
            
            return [TextContent(type="text", text=text)]
            
        except Exception as e:
            logger.error(f"Failed to list types: {e}")
            error_text = f"❌ Failed to list types:\n\n{str(e)}"
            return [TextContent(type="text", text=error_text)]
