"""
List work packages with optional pagination.
"""

import logging
from typing import Any, List

from mcp.types import Tool, TextContent

from core.base_tool import BaseTool
from core.client import OpenProjectClient

logger = logging.getLogger(__name__)


class ListWorkPackagesTool(BaseTool):
    """Tool for listing work packages."""

    def get_definition(self) -> Tool:
        """Return the MCP tool definition."""
        return Tool(
            name="list_work_packages",
            description="List work packages with optional pagination",
            inputSchema={
                "type": "object",
                "properties": {
                    "project_id": {
                        "type": "integer",
                        "description": "Project ID (optional, for project-specific work packages)"
                    },
                    "status": {
                        "type": "string",
                        "enum": ["open", "closed", "all"],
                        "default": "open",
                        "description": "Status filter (open, closed, all)"
                    },
                    "offset": {
                        "type": "integer",
                        "description": "Starting index for pagination (optional, default: 1)"
                    },
                    "page_size": {
                        "type": "integer",
                        "description": "Number of results per page (optional, default: 50000)"
                    }
                },
                "required": []
            }
        )

    async def execute(self, arguments: dict[str, Any]) -> List[TextContent]:
        """Execute the tool."""
        project_id = arguments.get("project_id")
        offset = arguments.get("offset")
        page_size = arguments.get("page_size")

        try:
            client = self.client
            result = await client.get_work_packages(
                project_id=project_id,
                offset=offset,
                page_size=page_size
            )
            
            work_packages = result.get("_embedded", {}).get("elements", [])
            
            if not work_packages:
                return [TextContent(type="text", text="No work packages found.")]
            
            formatted = []
            for wp in work_packages:
                wp_id = wp.get("id", "")
                subject = wp.get("subject", "")
                wp_type = wp.get("_links", {}).get("type", {}).get("title", "Unknown")
                status = wp.get("_links", {}).get("status", {}).get("title", "Unknown")
                
                formatted.append(f"ID: {wp_id}, Subject: {subject}, Type: {wp_type}, Status: {status}")
            
            return [TextContent(
                type="text",
                text=f"Found {len(work_packages)} work packages:\n\n" + "\n".join(formatted)
            )]
        except Exception as e:
            logger.error(f"Error listing work packages: {e}")
            return [TextContent(type="text", text=f"❌ Error: {str(e)}")]


