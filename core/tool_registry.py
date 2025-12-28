"""
Tool Registry - Dynamic tool discovery and management

Discovers and registers all tools from the /tools directory automatically.
Supports category-based organization and dynamic loading.
"""

import os
import importlib
import logging
import time
from typing import Dict, Optional
from pathlib import Path

from core.base_tool import BaseTool
from core.client import OpenProjectClient

logger = logging.getLogger(__name__)


class ToolRegistry:
    """Registry for dynamically discovering and managing MCP tools"""

    def __init__(self):
        self.tools: Dict[str, BaseTool] = {}
        self._discovered = False

    def discover_tools(self, client: OpenProjectClient) -> Dict[str, BaseTool]:
        """
        Discover all tools from the /tools directory
        
        Args:
            client: OpenProjectClient instance to pass to tools
            
        Returns:
            Dictionary mapping tool names to tool instances
        """
        if self._discovered:
            return self.tools
        
        # Start timing tool discovery
        start_time = time.time()
        
        # Get the tools directory path
        base_dir = Path(__file__).parent.parent
        tools_dir = base_dir / "tools"
        
        if not tools_dir.exists():
            logger.error(f"Tools directory not found: {tools_dir}")
            return self.tools
        
        logger.info(f"Discovering tools from: {tools_dir}")
        
        # Iterate through category directories
        for category_dir in sorted(tools_dir.iterdir()):
            if not category_dir.is_dir() or category_dir.name.startswith("_"):
                continue
            
            category_name = category_dir.name
            logger.debug(f"Scanning category: {category_name}")
            
            # Iterate through tool files in category
            for tool_file in sorted(category_dir.iterdir()):
                if not tool_file.is_file() or not tool_file.name.endswith(".py"):
                    continue
                if tool_file.name.startswith("_"):
                    continue
                
                # Build module path: tools.category.tool_file
                module_name = tool_file.stem
                module_path = f"tools.{category_name}.{module_name}"
                
                try:
                    # Import the module
                    module = importlib.import_module(module_path)
                    
                    # Find the tool class (should be a subclass of BaseTool)
                    tool_class = None
                    for attr_name in dir(module):
                        attr = getattr(module, attr_name)
                        if (
                            isinstance(attr, type)
                            and issubclass(attr, BaseTool)
                            and attr is not BaseTool
                        ):
                            tool_class = attr
                            break
                    
                    if tool_class:
                        # Instantiate the tool
                        tool_instance = tool_class(client)
                        tool_definition = tool_instance.get_definition()
                        tool_name = tool_definition.name
                        
                        # Register the tool
                        self.tools[tool_name] = tool_instance
                        logger.debug(f"✓ Registered tool: {tool_name}")
                    else:
                        logger.warning(
                            f"No BaseTool subclass found in {module_path}"
                        )
                
                except Exception as e:
                    logger.error(
                        f"Failed to load tool from {module_path}: {e}",
                        exc_info=True
                    )
        
        self._discovered = True
        
        # Calculate and log discovery time
        discovery_time = (time.time() - start_time) * 1000  # Convert to milliseconds
        logger.info(
            f"Discovery complete: {len(self.tools)} tools registered in {discovery_time:.2f}ms"
        )
        
        return self.tools

    def get_tool(self, name: str) -> Optional[BaseTool]:
        """
        Get a tool by name
        
        Args:
            name: Tool name (e.g., "mcp_openproject_list_projects")
            
        Returns:
            Tool instance or None if not found
        """
        return self.tools.get(name)

    def list_tools(self) -> Dict[str, BaseTool]:
        """Get all registered tools"""
        return self.tools.copy()
