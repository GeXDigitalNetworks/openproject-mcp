"""Export a user-defined view (query) to XLSX format."""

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
from mcp.types import TextContent
from tools.views.view_helpers import (
    COLUMN_MAPPING,
    build_hierarchy,
    extract_column_value,
    find_project_by_name,
    find_query_by_name,
)

try:
    from openpyxl import Workbook
    from openpyxl.styles import Alignment, Font, PatternFill

    OPENPYXL_AVAILABLE = True
except ImportError:
    OPENPYXL_AVAILABLE = False


class ExportViewTool(BaseTool):
    """Export a user-defined view (query) to XLSX format with columns and filters exactly as shown in web."""

    @property
    def name(self) -> str:
        return "export_view"

    @property
    def description(self) -> str:
        return "Export a user-defined view (query) to XLSX format with columns and filters exactly as shown in web"

    @property
    def input_schema(self) -> dict:
        return {
            "type": "object",
            "properties": {
                "query_id": {
                    "type": "integer",
                    "description": "Query/View ID to export (optional if query_name provided)",
                },
                "query_name": {
                    "type": "string",
                    "description": "Query/View name to export (optional if query_id provided)",
                },
                "project_id": {
                    "type": "integer",
                    "description": "Project ID to search for view (optional if project_name provided)",
                },
                "project_name": {
                    "type": "string",
                    "description": "Project name to search for view (optional if project_id provided)",
                },
                "output_file": {
                    "type": "string",
                    "description": "Output file path (e.g., /tmp/export.xlsx)",
                },
            },
            "required": ["output_file"],
        }

    async def execute(self, arguments: dict) -> list:
        """Execute the tool."""
        if not OPENPYXL_AVAILABLE:
            return [TextContent(type="text", text="❌ Error: openpyxl library not installed. Install with: pip install openpyxl")]

        query_id = arguments.get("query_id")
        query_name = arguments.get("query_name")
        project_id = arguments.get("project_id")
        project_name = arguments.get("project_name")
        output_file = arguments["output_file"]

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
                return [TextContent(type="text", text=f"❌ Error getting query results for '{query_name}' (ID {query_id}): {str(e)}")]

            # Get column configuration from query
            columns = query.get("columns", [])

            # Create workbook
            wb = Workbook()
            ws = wb.active
            ws.title = query_name[:31]  # Excel sheet name limit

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

            # Write header row
            header_fill = PatternFill(
                start_color="366092", end_color="366092", fill_type="solid"
            )
            header_font = Font(bold=True, color="FFFFFF")

            for col_idx, col_id in enumerate(column_ids, start=1):
                cell = ws.cell(row=1, column=col_idx)
                cell.value = COLUMN_MAPPING.get(col_id, col_id.title())
                cell.fill = header_fill
                cell.font = header_font
                cell.alignment = Alignment(horizontal="left", vertical="center")

            # Build hierarchy and get ordered work packages
            ordered_work_packages, _ = build_hierarchy(work_packages)

            # Write data rows with hierarchy support
            for row_idx, (wp, indent_level) in enumerate(
                ordered_work_packages, start=2
            ):
                for col_idx, col_id in enumerate(column_ids, start=1):
                    value = extract_column_value(wp, col_id, indent_level)
                    cell = ws.cell(row=row_idx, column=col_idx, value=value if value else "")

                    # Apply indentation styling for subject column
                    if col_id == "subject" and indent_level > 0:
                        cell.font = Font(italic=True)
                        # Light gray background for child items
                        cell.fill = PatternFill(
                            start_color="F5F5F5", end_color="F5F5F5", fill_type="solid"
                        )

            # Auto-adjust column widths
            for col_idx, col_id in enumerate(column_ids, start=1):
                max_length = len(COLUMN_MAPPING.get(col_id, col_id.title()))
                for row_idx in range(2, len(ordered_work_packages) + 2):
                    cell_value = ws.cell(row=row_idx, column=col_idx).value
                    if cell_value:
                        max_length = max(
                            max_length, len(str(cell_value)[:50])
                        )  # Limit to 50 chars
                ws.column_dimensions[
                    ws.cell(row=1, column=col_idx).column_letter
                ].width = min(max_length + 2, 50)

            # Save workbook
            wb.save(output_file)

            text = "✅ View exported successfully\n\n"
            text += f"- **Query**: {query_name}\n"
            text += f"- **Work Packages**: {len(ordered_work_packages)}\n"
            text += f"- **Columns**: {len(column_ids)}\n"
            text += f"- **Output File**: {output_file}\n"

            return [TextContent(type="text", text=text)]

        except Exception as e:
            return [TextContent(type="text", text=f"❌ Error exporting view: {str(e)}")]
