"""Manage MCP Tool - API testing and MCP information"""

import logging
from typing import Dict, List

from mcp.types import Tool, TextContent
from core.base_tool import BaseTool
from core.metadata import get_metadata

logger = logging.getLogger(__name__)


class ManageMcpTool(BaseTool):
    """Tool to manage MCP operations: test API connection and show MCP info"""
    
    def get_definition(self) -> Tool:
        return Tool(
            name="manage_mcp",
            description="Manage MCP operations: test API connection or show MCP information",
            inputSchema={
                "type": "object",
                "properties": {
                    "action": {
                        "type": "string",
                        "enum": ["test_api_connection", "show_mcp_info"],
                        "description": "Action to perform: test_api_connection (test OpenProject API) or show_mcp_info (display MCP metadata)"
                    }
                },
                "required": ["action"],
            },
        )
    
    async def execute(self, arguments: Dict) -> List[TextContent]:
        action = arguments.get("action")
        
        if action == "test_api_connection":
            return await self._test_api_connection()
        elif action == "show_mcp_info":
            return await self._show_mcp_info()
        else:
            return [TextContent(
                type="text",
                text=f"[ERROR] Invalid action: {action}. Must be 'test_api_connection' or 'show_mcp_info'."
            )]
    
    async def _test_api_connection(self) -> List[TextContent]:
        """Test OpenProject API connection"""
        try:
            result = await self.client.test_connection()
            
            # Connection is successful if we reach here
            host_status = "ONLINE"
            
            # Get the base URL from client
            host_url = self.client.base_url
            
            # Verify if this is actually an OpenProject API
            # OpenProject API root returns _type: "Root" and has specific _links
            is_openproject = False
            if result.get('_type') == 'Root' and '_links' in result:
                # Check for OpenProject-specific links
                links = result.get('_links', {})
                openproject_markers = ['workPackages', 'projects', 'user', 'priorities', 'statuses', 'types']
                if any(marker in links for marker in openproject_markers):
                    is_openproject = True
            
            # Determine product name
            if is_openproject:
                # Determine if Cloud or On Premise
                if "openproject.com" in host_url.lower() or "my.openproject.com" in host_url.lower():
                    host_product_name = "OpenProject Cloud"
                else:
                    host_product_name = "OpenProject On Premise"
            else:
                # Server is online but doesn't appear to be OpenProject
                if result.get('_type'):
                    host_product_name = "Unknown (Not an OpenProject Server)"
                else:
                    host_product_name = "Unknown Product"
            
            # Get API version
            host_api_version = "/api/v3" if is_openproject else "Unknown"
            
            text = "[SUCCESS] Connection successful!\n\n"
            text += f"**Host Status**: {host_status}\n"
            text += f"**Host Product Name**: {host_product_name}\n"
            text += f"**Host URL**: {host_url}\n"
            text += f"**Host API Version**: {host_api_version}\n"
            
            if not is_openproject:
                text += f"\n[WARNING] The server responded but does not appear to be an OpenProject API.\n"
            
            return [TextContent(type="text", text=text)]
            
        except Exception as e:
            logger.error(f"Connection test failed: {e}")
            
            # Get the base URL from client for offline display
            try:
                base_url = self.client.base_url
            except:
                base_url = "N/A"
            
            error_text = "[ERROR] Connection failed!\n\n"
            error_text += f"**Host Status**: OFFLINE\n"
            error_text += f"**Host Product Name**: N/A\n"
            error_text += f"**Host URL**: {base_url}\n"
            error_text += f"**Host API Version**: N/A\n"
            error_text += f"\n**Error**: {str(e)}"
            
            return [TextContent(type="text", text=error_text)]
    
    async def _show_mcp_info(self) -> List[TextContent]:
        """Show MCP metadata and version information"""
        try:
            metadata = get_metadata()
            
            text = f"**{metadata['title']}**\n"
            text += "=" * 50 + "\n\n"
            text += f"**Name:**         {metadata['name']}\n"
            text += f"**Version:**      {metadata['version']}\n"
            text += f"**API Version:**  {metadata['api_version']}\n"
            text += f"**Released:**     {metadata['release_date']}\n"
            text += f"**Organization:** {metadata['organization']}\n"
            text += f"**URL:**          {metadata['url']}\n"
            text += f"**License:**      {metadata['license']}\n"
            text += f"**Comments:**     {metadata['comments']}\n"
            
            return [TextContent(type="text", text=text)]
            
        except Exception as e:
            logger.error(f"Failed to retrieve MCP info: {e}")
            error_text = f"[ERROR] Failed to retrieve MCP information:\n\n{str(e)}"
            return [TextContent(type="text", text=error_text)]
