"""Check Permissions Tool"""

import logging
from typing import Dict, List

from mcp.types import Tool, TextContent
from core.base_tool import BaseTool

logger = logging.getLogger(__name__)


class CheckPermissionsTool(BaseTool):
    """Tool to check user permissions and capabilities"""
    
    def get_definition(self) -> Tool:
        return Tool(
            name="check_permissions",
            description="Check current user permissions and capabilities",
            inputSchema={
                "type": "object",
                "properties": {},
                "required": [],
            },
        )
    
    async def execute(self, arguments: Dict) -> List[TextContent]:
        try:
            result = await self.client.check_permissions()
            
            text = "**Current User Permissions:**\n\n"
            text += f"- **Name**: {result.get('name', 'N/A')}\n"
            text += f"- **ID**: {result.get('id', 'N/A')}\n"
            text += f"- **Email**: {result.get('email', 'N/A')}\n"
            text += f"- **Status**: {result.get('status', 'N/A')}\n"
            text += f"- **Administrator**: {'Yes' if result.get('admin') else 'No'}\n"
            text += f"- **Language**: {result.get('language', 'N/A')}\n"
            text += f"- **Created**: {result.get('createdAt', 'N/A')}\n"
            
            # Check available actions
            if "_links" in result:
                text += "\n**Available Actions:**\n"
                actions = result["_links"]
                for action in ["memberships", "updateImmediately", "lock", "delete"]:
                    if action in actions:
                        text += f"- {action}: Available\n"
            
            text += "\n**Tip**: Use this information to understand why certain operations may fail due to insufficient permissions."
            
            return [TextContent(type="text", text=text)]
            
        except Exception as e:
            logger.error(f"Failed to check permissions: {e}")
            error_text = f"[ERROR] Failed to check permissions:\n\n{str(e)}"
            return [TextContent(type="text", text=error_text)]
