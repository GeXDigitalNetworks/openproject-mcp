#!/usr/bin/env python3
"""
MCP Tool Invoker - Core utility for programmatically invoking MCP tools.

This module provides functions to call OpenProject MCP tools and capture their responses.
"""

import sys
import os
from pathlib import Path

# Add project root to path
project_root = Path(__file__).parent.parent.parent
sys.path.insert(0, str(project_root))

from core.client import OpenProjectClient
from core.config import get_config


class MCPInvoker:
    """Invoke MCP tools programmatically."""
    
    def __init__(self):
        """Initialize the MCP invoker with client."""
        self.config = get_config()
        self.client = OpenProjectClient(
            base_url=self.config.openproject_url,
            api_key=self.config.api_key
        )
    
    async def invoke_tool(self, tool_name: str, arguments: dict = None) -> dict:
        """
        Invoke a specific MCP tool.
        
        Args:
            tool_name: Name of the tool (e.g., 'list_projects')
            arguments: Dictionary of arguments for the tool
            
        Returns:
            dict: Tool execution result with status, output, and error (if any)
        """
        arguments = arguments or {}
        result = {
            "tool": tool_name,
            "status": "unknown",
            "output": None,
            "error": None
        }
        
        try:
            # Map tool names to client methods
            if hasattr(self, f"_invoke_{tool_name}"):
                method = getattr(self, f"_invoke_{tool_name}")
                result["output"] = await method(arguments)
                result["status"] = "pass"
            else:
                result["error"] = f"Tool '{tool_name}' not implemented in invoker"
                result["status"] = "skip"
        except Exception as e:
            result["error"] = str(e)
            result["status"] = "fail"
        
        return result
    
    # Utility methods
    async def _invoke_manage_mcp(self, args: dict):
        """Manage MCP operations."""
        action = args.get("action", "test_api_connection")
        if action == "test_api_connection":
            return {"status": "connected", "api_url": self.config.openproject_url}
        elif action == "show_mcp_info":
            return {"name": "OpenProject MCP", "version": "1.1.3"}
        return {"error": "Invalid action"}
    
    async def _invoke_check_permissions(self, args: dict):
        """Check user permissions."""
        user = await self.client.get_current_user()
        return user
    
    # Project methods
    async def _invoke_list_projects(self, args: dict):
        """List projects."""
        return await self.client.get_projects(
            active_only=args.get("active_only", True)
        )
    
    async def _invoke_get_project(self, args: dict):
        """Get project by ID."""
        return await self.client.get_project(args["project_id"])
    
    async def _invoke_get_subprojects_of(self, args: dict):
        """Get subprojects."""
        return await self.client.get_subprojects(args["parent_project_id"])
    
    async def _invoke_create_project(self, args: dict):
        """Create project."""
        return await self.client.create_project(
            name=args["name"],
            identifier=args["identifier"],
            description=args.get("description"),
            parent_id=args.get("parent_id"),
            public=args.get("public", False)
        )
    
    async def _invoke_update_project(self, args: dict):
        """Update project."""
        return await self.client.update_project(
            project_id=args["project_id"],
            name=args.get("name"),
            identifier=args.get("identifier"),
            description=args.get("description"),
            parent_id=args.get("parent_id"),
            public=args.get("public"),
            status=args.get("status")
        )
    
    async def _invoke_delete_project(self, args: dict):
        """Delete project."""
        return await self.client.delete_project(args["project_id"])
    
    # Work Package methods
    async def _invoke_list_work_packages(self, args: dict):
        """List work packages."""
        return await self.client.get_work_packages(
            project_id=args.get("project_id"),
            status=args.get("status", "open"),
            offset=args.get("offset", 1),
            page_size=args.get("page_size", 100)
        )
    
    async def _invoke_get_work_package(self, args: dict):
        """Get work package."""
        return await self.client.get_work_package(args["work_package_id"])
    
    # User methods
    async def _invoke_list_users(self, args: dict):
        """List users."""
        return await self.client.get_users(
            active_only=args.get("active_only", True)
        )
    
    async def _invoke_get_user(self, args: dict):
        """Get user by ID."""
        return await self.client.get_user(args["user_id"])
    
    async def _invoke_list_user_projects(self, args: dict):
        """List user projects."""
        return await self.client.get_user_projects(args["user_id"])
    
    # Add more tool implementations as needed...


async def main():
    """Test the invoker."""
    import asyncio
    
    invoker = MCPInvoker()
    
    # Test connection
    print("Testing connection...")
    result = await invoker.invoke_tool("test_connection")
    print(f"Result: {result}")
    
    # Test list_projects
    print("\nTesting list_projects...")
    result = await invoker.invoke_tool("list_projects", {"active_only": True})
    print(f"Status: {result['status']}")
    if result['output']:
        print(f"Found {len(result['output'].get('_embedded', {}).get('elements', []))} projects")


if __name__ == "__main__":
    import asyncio
    asyncio.run(main())
