"""List Statuses Tool"""

import logging
from typing import Dict, List

from mcp.types import Tool, TextContent
from core.base_tool import BaseTool

logger = logging.getLogger(__name__)


class ListStatusesTool(BaseTool):
    """Tool to list available work package statuses"""
    
    def get_definition(self) -> Tool:
        return Tool(
            name="list_statuses",
            description="List available work package statuses",
            inputSchema={
                "type": "object",
                "properties": {},
            },
        )
    
    async def execute(self, arguments: Dict) -> List[TextContent]:
        try:
            result = await self.client.get_statuses()
            
            statuses = result.get("_embedded", {}).get("elements", [])
            
            if not statuses:
                text = "No statuses found."
            else:
                text = f"**Available Statuses** ({len(statuses)} total):\n\n"
                for status in statuses:
                    text += f"- **{status.get('name', 'Unknown')}** (ID: {status.get('id', 'N/A')})\n"
                    if status.get("isClosed"):
                        text += f"  - Type: Closed\n"
                    else:
                        text += f"  - Type: Open\n"
            
            return [TextContent(type="text", text=text)]
            
        except Exception as e:
            logger.error(f"Failed to list statuses: {e}")
            error_text = f"❌ Failed to list statuses:\n\n{str(e)}"
            return [TextContent(type="text", text=error_text)]
