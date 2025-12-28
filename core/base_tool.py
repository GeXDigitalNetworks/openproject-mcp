"""Base tool interface for OpenProject MCP tools"""

from abc import ABC, abstractmethod
from typing import Dict, List
from mcp.types import Tool, TextContent

from core.client import OpenProjectClient


class BaseTool(ABC):
    """Base class for all OpenProject MCP tools"""
    
    def __init__(self, client: OpenProjectClient):
        """
        Initialize the tool with an OpenProject client.
        
        Args:
            client: OpenProjectClient instance
        """
        self.client = client
    
    def get_definition(self) -> Tool:
        """
        Return the MCP Tool definition for this tool.
        Supports both new method-based and old property-based patterns.
        
        Returns:
            Tool: MCP Tool schema with name, description, and inputSchema
        """
        # Check if tool uses old property-based pattern
        if hasattr(self, 'name') and hasattr(self, 'description') and hasattr(self, 'input_schema'):
            return Tool(
                name=self.name,
                description=self.description,
                inputSchema=self.input_schema
            )
        # Otherwise this method should be overridden by subclass
        raise NotImplementedError("Tool must either implement get_definition() or provide name, description, and input_schema properties")
    
    @abstractmethod
    async def execute(self, arguments: Dict) -> List[TextContent]:
        """
        Execute the tool with the given arguments.
        
        Args:
            arguments: Tool arguments from MCP call_tool request
        
        Returns:
            List[TextContent]: Tool execution results
        """
        pass
