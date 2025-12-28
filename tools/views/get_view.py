"""Retrieve a user-defined view (query) with the same fields as export_view for LLM consumption."""

from core.base_tool import BaseTool
from mcp.types import TextContent
from mcp.types import TextContent
from mcp.types import TextContent
from mcp.types import TextContent
from mcp.types import TextContent
from mcp.types import TextContent
from mcp.types import TextContent
from mcp.types import TextContent
from mcp.types import TextContent
from tools.views.view_helpers import (
    COLUMN_MAPPING,
    build_hierarchy,
    extract_column_value,
    find_project_by_name,
    find_query_by_name,
)


class GetViewTool(BaseTool):
    """Retrieve a user-defined view (query) with the same fields as export_view for LLM consumption."""

    @property
    def name(self) -> str:
        return "get_view"

    @property
    def description(self) -> str:
        return "Retrieve a user-defined view (query) with the same fields as export_view for LLM consumption"

    @property
    def input_schema(self) -> dict:
        return {
            "type": "object",
            "properties": {
                "query_id": {
                    "type": "integer",
                    "description": "Query/View ID to retrieve (optional if query_name provided)",
                },
                "query_name": {
                    "type": "string",
                    "description": "Query/View name to retrieve (optional if query_id provided)",
                },
                "project_id": {
                    "type": "integer",
                    "description": "Project ID to search for view (optional if project_name provided)",
                },
                "project_name": {
                    "type": "string",
                    "description": "Project name to search for view (optional if project_id provided)",
                },
            },
            "required": [],
        }

    async def execute(self, arguments: dict) -> list:
        """Execute the tool."""
        query_id = arguments.get("query_id")
        query_name = arguments.get("query_name")
        project_id = arguments.get("project_id")
        project_name = arguments.get("project_name")

        # Validate that at least one identifier is provided
        if not query_id and not query_name:
            return [TextContent(type="text", text="❌ Error: Please provide either query_id or query_name")]

        try:
            # If project_name is provided, search for the project
            if project_name and not project_id:
                matching_project = await find_project_by_name(
                    self.client, project_name
                )
                if not matching_project:
                    projects_result = await self.client.get_projects()
                    projects = projects_result.get("_embedded", {}).get("elements", [])
                    available = ", ".join(
                        [
                            f"'{p.get('name')}' (ID: {p.get('id')})"
                            for p in projects[:10]
                        ]
                    )
                    return [TextContent(type="text", text=f"❌ Error: Project '{project_name}' not found.\n\nAvailable projects: {available}")]
                project_id = matching_project.get("id")

            # If query_name is provided, search for the query
            if query_name and not query_id:
                try:
                    matching_query = await find_query_by_name(
                        self.client, query_name, project_id
                    )
                    if not matching_query:
                        queries_result = await self.client.get_queries(project_id)
                        queries = queries_result.get("_embedded", {}).get("elements", [])
                        if not queries:
                            project_info = (
                                f" in project ID {project_id}" if project_id else ""
                            )
                            return [TextContent(type="text", text=f"❌ Error: No views/queries found{project_info}. The project might not have any saved views.")]
                        available = ", ".join(
                            [
                                f"'{q.get('name')}' (ID: {q.get('id')})"
                                for q in queries[:15]
                            ]
                        )
                        project_info = (
                            f" in project ID {project_id}" if project_id else ""
                        )
                        return [TextContent(type="text", text=f"❌ Error: Query/View '{query_name}' not found{project_info}.\n\nAvailable views ({len(queries)} total): {available}")]
                    query_id = matching_query.get("id")
                except Exception as e:
                    return [TextContent(type="text", text=f"❌ Error searching for queries: {str(e)}")]

            # Get query details
            try:
                query = await self.client.get_query(query_id, project_id)
                query_name = query.get("name", f"Query {query_id}")
            except Exception as e:
                # Query metadata unavailable - use fallback and continue
                query_name = f"Query {query_id}"
                query = {"columns": []}

            # Get query results (work packages)
            try:
                results = await self.client.get_query_results(query_id, project_id)
                work_packages = results.get("_embedded", {}).get("elements", [])
            except Exception as e:
                import traceback
                error_details = f"Error: {str(e)}\n\nTraceback:\n{traceback.format_exc()}"
                return [TextContent(type="text", text=f"❌ Error getting query results for '{query_name}' (ID {query_id}):\n\n{error_details}")]

            # Get column configuration from query
            columns = query.get("columns", [])

            # Extract column names
            if columns:
                column_ids = [
                    col.get("id")
                    or col.get("_links", {}).get("self", {}).get("href", "").split("/")[-1]
                    for col in columns
                ]
            else:
                # Default columns if not specified
                column_ids = ["id", "subject", "type", "status", "assignee", "dueDate"]

            # Ensure essential columns are always included
            essential_columns = [
                "startDate",
                "dueDate",
                "estimatedTime",
                "spentTime",
                "budget",
            ]
            for essential_col in essential_columns:
                if essential_col not in column_ids:
                    column_ids.append(essential_col)

            # Build hierarchy and get ordered work packages
            ordered_work_packages, _ = build_hierarchy(work_packages)

            # Build structured data
            view_data = []
            for wp, indent_level in ordered_work_packages:
                row_data = {}

                for col_id in column_ids:
                    value = extract_column_value(wp, col_id, indent_level)
                    # Store with display name
                    display_name = COLUMN_MAPPING.get(col_id, col_id.title())
                    row_data[display_name] = value if value else ""

                # Add hierarchy metadata
                row_data["_indent_level"] = indent_level
                view_data.append(row_data)

            # Format output text
            text = f"**View: {query_name}**\n\n"
            text += f"Total work packages: {len(ordered_work_packages)}\n"
            text += f"Columns: {', '.join([COLUMN_MAPPING.get(col, col.title()) for col in column_ids])}\n\n"

            # Add table representation
            text += "**Data:**\n\n"
            for row_data in view_data:
                indent = "  " * row_data.get("_indent_level", 0)
                subject = row_data.get("Subject", "")
                wp_id = row_data.get("ID", "")
                status = row_data.get("Status", "")
                assignee = row_data.get("Assignee", "")
                due_date = row_data.get("Finish Date", "")

                text += f"{indent}- **#{wp_id}**: {subject}"
                if status:
                    text += f" [{status}]"
                if assignee:
                    text += f" @{assignee}"
                if due_date:
                    text += f" | Due: {due_date}"
                text += "\n"

                # Add additional fields if present
                details = []
                for key, value in row_data.items():
                    if (
                        key
                        not in [
                            "ID",
                            "Subject",
                            "Status",
                            "Assignee",
                            "Finish Date",
                            "_indent_level",
                        ]
                        and value
                    ):
                        details.append(f"{key}: {value}")
                if details:
                    text += f"{indent}  {' | '.join(details)}\n"

            return [TextContent(type="text", text=text)]

        except Exception as e:
            return [TextContent(type="text", text=f"❌ Error retrieving view: {str(e)}")]
