"""List Priorities Tool"""

import logging
from typing import Dict, List

from mcp.types import Tool, TextContent
from core.base_tool import BaseTool

logger = logging.getLogger(__name__)


class ListPrioritiesTool(BaseTool):
    """Tool to list available work package priorities"""
    
    def get_definition(self) -> Tool:
        return Tool(
            name="list_priorities",
            description="List available work package priorities",
            inputSchema={
                "type": "object",
                "properties": {},
            },
        )
    
    async def execute(self, arguments: Dict) -> List[TextContent]:
        try:
            result = await self.client.get_priorities()
            
            priorities = result.get("_embedded", {}).get("elements", [])
            
            if not priorities:
                text = "No priorities found."
            else:
                text = f"**Available Priorities** ({len(priorities)} total):\n\n"
                for priority in priorities:
                    text += f"- **{priority.get('name', 'Unknown')}** (ID: {priority.get('id', 'N/A')})\n"
                    if priority.get("position"):
                        text += f"  - Position: {priority['position']}\n"
                    if priority.get("isDefault"):
                        text += f"  - Default: Yes\n"
            
            return [TextContent(type="text", text=text)]
            
        except Exception as e:
            logger.error(f"Failed to list priorities: {e}")
            error_text = f"❌ Failed to list priorities:\n\n{str(e)}"
            return [TextContent(type="text", text=error_text)]
