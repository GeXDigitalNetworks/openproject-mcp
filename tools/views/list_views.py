#!/usr/bin/env python3
"""
Tool for listing available queries/views in OpenProject.
"""

import logging
from typing import Dict, List, Any, Optional
from datetime import datetime
from mcp.types import TextContent

from core.base_tool import BaseTool
from tools.views.view_helpers import find_project_by_name

logger = logging.getLogger(__name__)


class ListViewsTool(BaseTool):
    """Tool for listing available queries/views."""

    @property
    def name(self) -> str:
        return "list_views"

    @property
    def description(self) -> str:
        return "List available queries/views in OpenProject with filtering options"

    @property
    def input_schema(self) -> dict:
        return {
            "type": "object",
            "properties": {
                "project_id": {
                    "type": "integer",
                    "description": "Filter by project ID (optional)"
                },
                "project_name": {
                    "type": "string",
                    "description": "Filter by project name (optional, uses fuzzy matching)"
                },
                "query_name_filter": {
                    "type": "string",
                    "description": "Filter by query name pattern (case-insensitive, client-side)"
                },
                "public_only": {
                    "type": "boolean",
                    "description": "Show only public views (default: false)"
                },
                "updated_after": {
                    "type": "string",
                    "description": "Filter views updated after this date (ISO 8601 format)"
                },
                "include_global": {
                    "type": "boolean",
                    "description": "Include global queries (project = null). Default: true"
                },
                "page_size": {
                    "type": "integer",
                    "description": "Number of results per page (max 100, default 100)"
                },
                "page": {
                    "type": "integer",
                    "description": "Page number for pagination (default 1)"
                }
            },
            "required": []
        }

    async def execute(self, arguments: Dict[str, Any]) -> List[TextContent]:
        """Execute the tool."""
        try:
            # Extract parameters
            project_id = arguments.get("project_id")
            project_name = arguments.get("project_name")
            query_name_filter = arguments.get("query_name_filter", "").lower()
            public_only = arguments.get("public_only", False)
            updated_after = arguments.get("updated_after")
            include_global = arguments.get("include_global", True)
            page_size = min(arguments.get("page_size", 100), 100)
            page = arguments.get("page", 1)
            offset = (page - 1) * page_size

            # Resolve project name to ID if provided
            if project_name and not project_id:
                project = await find_project_by_name(self.client, project_name)
                if not project:
                    return [TextContent(
                        type="text",
                        text=f"❌ Project '{project_name}' not found"
                    )]
                project_id = project.get("id")

            # Build API filters
            filters = []
            
            # Updated after filter
            if updated_after:
                try:
                    # Validate ISO 8601 format
                    datetime.fromisoformat(updated_after.replace('Z', '+00:00'))
                    filters.append({
                        "updatedAt": {
                            "operator": ">d",
                            "values": [updated_after]
                        }
                    })
                except ValueError:
                    return [TextContent(
                        type="text",
                        text=f"❌ Invalid date format. Use ISO 8601 (e.g., '2026-01-01T00:00:00Z')"
                    )]

            # Fetch queries from API
            result = await self.client.get_queries(
                project_id=project_id,
                filters=filters if filters else None,
                page_size=page_size,
                offset=offset
            )

            # Extract queries
            queries = result.get("_embedded", {}).get("elements", [])
            total = result.get("total", 0)
            count = result.get("count", 0)

            # Client-side filtering
            filtered_queries = []
            for query in queries:
                # Name filter (client-side)
                if query_name_filter:
                    query_name = query.get("name", "").lower()
                    if query_name_filter not in query_name:
                        continue

                # Public only filter
                if public_only and not query.get("public", False):
                    continue

                # Global queries handling
                project_link = query.get("_links", {}).get("project", {})
                is_global = project_link.get("href") is None
                
                if not include_global and is_global:
                    continue

                filtered_queries.append(query)

            # Format output
            if not filtered_queries:
                text = "**No views found**\n\n"
                if query_name_filter or public_only or not include_global:
                    text += "Try adjusting your filters:\n"
                    if query_name_filter:
                        text += f"- Name filter: '{query_name_filter}'\n"
                    if public_only:
                        text += f"- Public only: {public_only}\n"
                    if not include_global:
                        text += f"- Excluding global views\n"
                return [TextContent(type="text", text=text)]

            text = f"**Available Views/Queries**\n\n"
            text += f"Found {len(filtered_queries)} view(s)"
            if len(filtered_queries) < count:
                text += f" (filtered from {count} total)"
            text += "\n\n"

            # Pagination info
            if total > page_size:
                total_pages = (total + page_size - 1) // page_size
                text += f"📄 Page {page} of {total_pages} | Total: {total} views\n\n"

            # List queries
            for idx, query in enumerate(filtered_queries, 1):
                query_id = query.get("id")
                name = query.get("name", "Unnamed")
                is_public = query.get("public", False)
                starred = query.get("starred", False)
                
                # Project info
                project_link = query.get("_links", {}).get("project", {})
                if project_link.get("href"):
                    project_title = project_link.get("title", "Unknown")
                else:
                    project_title = "🌐 Global"
                
                # Creator info
                user_link = query.get("_links", {}).get("user", {})
                creator = user_link.get("title", "Unknown")
                
                # Updated timestamp
                updated = query.get("updatedAt", "Unknown")
                if updated != "Unknown":
                    try:
                        dt = datetime.fromisoformat(updated.replace('Z', '+00:00'))
                        updated = dt.strftime("%Y-%m-%d %H:%M")
                    except:
                        pass

                # Format entry
                text += f"{idx}. **{name}** (ID: #{query_id})\n"
                text += f"   - Project: {project_title}\n"
                text += f"   - Visibility: {'🔓 Public' if is_public else '🔒 Private'}"
                if starred:
                    text += " ⭐"
                text += "\n"
                text += f"   - Creator: {creator}\n"
                text += f"   - Updated: {updated}\n"
                
                # Description if available
                description = query.get("_links", {}).get("self", {}).get("title")
                if description and description != name:
                    text += f"   - Description: {description}\n"
                
                text += "\n"

            # Usage hint
            if filtered_queries:
                text += "---\n\n"
                text += "💡 **Usage Tips:**\n"
                text += "- Use view ID or name with `get_view` or `export_view` tools\n"
                text += "- Public views can be accessed by all users\n"
                text += "- Private views are only visible to their creator\n"
                text += "- Global views work across all projects\n"

            return [TextContent(type="text", text=text)]

        except Exception as e:
            logger.error(f"Error listing views: {e}", exc_info=True)
            return [TextContent(
                type="text",
                text=f"❌ Error listing views: {str(e)}"
            )]
