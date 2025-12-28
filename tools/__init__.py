"""Tools package for OpenProject MCP Server"""

import importlib
import pkgutil
import logging
from pathlib import Path
from typing import Dict, List

from mcp.types import Tool
from core.base_tool import BaseTool
from core.client import OpenProjectClient

logger = logging.getLogger(__name__)


class ToolRegistry:
    """Registry for discovering and managing MCP tools"""
    
    def __init__(self):
        self.tools: Dict[str, BaseTool] = {}
    
    def discover_tools(self, client: OpenProjectClient):
        """
        Automatically discover and register all tools from category subdirectories.
        
        Args:
            client: OpenProjectClient instance to pass to each tool
        """
        tools_dir = Path(__file__).parent
        
        # Iterate through category directories
        for category_path in tools_dir.iterdir():
            if not category_path.is_dir() or category_path.name.startswith('_'):
                continue
            
            category_name = category_path.name
            logger.debug(f"Discovering tools in category: {category_name}")
            
            # Import all tool modules in category
            for module_info in pkgutil.iter_modules([str(category_path)]):
                if module_info.name.startswith('_'):
                    continue
                
                try:
                    # Import module
                    module_path = f'tools.{category_name}.{module_info.name}'
                    module = importlib.import_module(module_path)
                    
                    # Find tool class (should end with 'Tool')
                    for attr_name in dir(module):
                        attr = getattr(module, attr_name)
                        if (isinstance(attr, type) and 
                            issubclass(attr, BaseTool) and 
                            attr != BaseTool):
                            # Instantiate and register tool
                            tool_instance = attr(client)
                            tool_def = tool_instance.get_definition()
                            self.tools[tool_def.name] = tool_instance
                            logger.debug(f"Registered tool: {tool_def.name}")
                            
                except Exception as e:
                    logger.error(f"Failed to load tool {module_info.name}: {e}")
        
        logger.info(f"Discovered {len(self.tools)} tools")
        return self.tools
    
    def get_tool(self, name: str) -> BaseTool:
        """
        Get tool by name.
        
        Args:
            name: Tool name
        
        Returns:
            BaseTool instance or None if not found
        """
        return self.tools.get(name)
    
    def list_tools(self) -> List[Tool]:
        """
        Get all tool definitions.
        
        Returns:
            List of MCP Tool definitions
        """
        return [tool.get_definition() for tool in self.tools.values()]


__all__ = ["ToolRegistry"]
