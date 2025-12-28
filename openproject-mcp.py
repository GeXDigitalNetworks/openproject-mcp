#!/usr/bin/env python3
"""
OpenProject MCP Server - Modular Architecture

A Model Context Protocol (MCP) server that provides integration with OpenProject API v3.
Uses dynamic tool discovery for extensibility and maintainability.

Environment variables required:
- OPENPROJECT_URL: Base URL of your OpenProject instance
- OPENPROJECT_API_KEY: API key for authentication
- OPENPROJECT_PROXY: (Optional) HTTP proxy URL

License: MIT
Version: 1.2.0
"""

import os
import logging
from typing import List, Optional
import asyncio
from dotenv import load_dotenv

from mcp.server import Server
from mcp.types import Tool, TextContent

from core.client import OpenProjectClient, __version__
from core.tool_registry import ToolRegistry

# Load environment variables
load_dotenv()

# Configure logging
logging.basicConfig(
    level=os.getenv("LOG_LEVEL", "INFO"),
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
)
logger = logging.getLogger(__name__)

# License information
__license__ = "MIT"


class OpenProjectMCPServer:
    """MCP Server for OpenProject integration with dynamic tool loading"""

    def __init__(self):
        self.server = Server("openproject-mcp")
        self.client: Optional[OpenProjectClient] = None
        self.tool_registry = ToolRegistry()
        self._setup_handlers()

    def _setup_handlers(self):
        """Register all MCP handlers"""

        @self.server.list_tools()
        async def list_tools() -> List[Tool]:
            """List available tools dynamically discovered from /tools directory"""
            if not self.client:
                logger.error("Client not initialized")
                return []
            
            # Discover and register all tools
            tools = self.tool_registry.discover_tools(self.client)
            
            # Convert to MCP Tool format
            return [tool.get_definition() for tool in tools.values()]

        @self.server.call_tool()
        async def call_tool(name: str, arguments: dict) -> List[TextContent]:
            """Execute a tool by name using ToolRegistry"""
            if not self.client:
                return [TextContent(
                    type="text",
                    text="Error: OpenProject client not initialized"
                )]
            
            try:
                # Get tool from registry
                tool_instance = self.tool_registry.get_tool(name)
                if not tool_instance:
                    return [TextContent(
                        type="text",
                        text=f"Error: Tool '{name}' not found"
                    )]
                
                # Execute tool (returns List[TextContent])
                result = await tool_instance.execute(arguments)
                
                return result
            
            except Exception as e:
                logger.error(f"Error executing tool {name}: {e}", exc_info=True)
                return [TextContent(
                    type="text",
                    text=f"Error executing {name}: {str(e)}"
                )]

    async def run(self):
        """Start the MCP server"""
        # Load configuration from environment
        base_url = os.getenv("OPENPROJECT_URL")
        api_key = os.getenv("OPENPROJECT_API_KEY")
        proxy = os.getenv("OPENPROJECT_PROXY")

        if not base_url or not api_key:
            logger.error("OPENPROJECT_URL or OPENPROJECT_API_KEY not set!")
            logger.info("Please set required environment variables in .env file")
        else:
            self.client = OpenProjectClient(base_url, api_key, proxy)
            logger.info(f"✅ OpenProject Client initialized for {base_url}")
            
            # Discover all tools
            discovered = self.tool_registry.discover_tools(self.client)
            logger.info(f"✅ Discovered {len(discovered)} tools from /tools directory")
            
            # Optional: Test connection on startup
            test_on_startup = os.getenv("TEST_CONNECTION_ON_STARTUP", "false").lower() == "true"
            if test_on_startup:
                try:
                    await self.client.test_connection()
                    logger.info("✅ API connection test successful!")
                except Exception as e:
                    logger.error(f"❌ API connection test failed: {e}")

        # Start the server
        from mcp.server.stdio import stdio_server

        async with stdio_server() as (read_stream, write_stream):
            await self.server.run(
                read_stream,
                write_stream,
                self.server.create_initialization_options()
            )


async def main():
    """Main entry point"""
    logger.info(f"Starting OpenProject MCP Server v{__version__} (Modular Architecture)")
    
    server = OpenProjectMCPServer()
    await server.run()


if __name__ == "__main__":
    asyncio.run(main())
