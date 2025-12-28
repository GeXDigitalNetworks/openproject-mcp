#!/usr/bin/env python3
"""
Tool for calculating total time spent on work packages.
Helps reconcile time entries and update estimated time.
"""

import logging
from typing import Dict, List, Any
from mcp.types import TextContent

from core.base_tool import BaseTool
from core.utils import parse_duration_to_hours, hours_to_duration

logger = logging.getLogger(__name__)


class CalculateWorkTimeTool(BaseTool):
    """Calculate total time spent on work packages with reconciliation."""

    @property
    def name(self) -> str:
        return "calculate_work_time"

    @property
    def description(self) -> str:
        return "Calculate total time spent on work packages, including existing entries and new sessions"

    @property
    def input_schema(self) -> dict:
        return {
            "type": "object",
            "properties": {
                "work_package_id": {
                    "type": "integer",
                    "description": "Work package ID to calculate time for"
                },
                "new_session_hours": {
                    "type": "number",
                    "description": "Hours for new work session to add to calculation (optional)"
                },
                "new_session_description": {
                    "type": "string",
                    "description": "Description for new session (optional, used when new_session_hours is provided)"
                },
                "update_estimate": {
                    "type": "boolean",
                    "description": "Update work package estimated time to match total (default: false)"
                },
                "include_breakdown": {
                    "type": "boolean",
                    "description": "Include detailed breakdown of all time entries (default: true)"
                }
            },
            "required": ["work_package_id"]
        }

    async def execute(self, arguments: Dict[str, Any]) -> List[TextContent]:
        """Execute the tool."""
        try:
            # Extract parameters
            wp_id = arguments["work_package_id"]
            new_hours = arguments.get("new_session_hours")
            new_desc = arguments.get("new_session_description", "New work session")
            update_estimate = arguments.get("update_estimate", False)
            include_breakdown = arguments.get("include_breakdown", True)

            # Validate work package exists
            try:
                wp_result = await self.client.get_work_package(wp_id)
            except Exception as e:
                return [TextContent(
                    type="text",
                    text=f"[ERROR] Work package #{wp_id} not found: {str(e)}"
                )]

            wp_name = wp_result.get("subject", "Unknown")
            
            # Get current estimated time
            current_estimate = wp_result.get("estimatedTime")
            current_hours = 0.0
            if current_estimate:
                current_hours = parse_duration_to_hours(current_estimate) or 0.0

            # Fetch existing time entries
            filters = None  # Will filter client-side
            time_entries_result = await self.client.get_time_entries(filters)
            all_entries = time_entries_result.get("_embedded", {}).get("elements", [])
            
            # Filter for this work package (client-side)
            wp_entries = [
                te for te in all_entries
                if te.get("_links", {}).get("workPackage", {}).get("href", "").endswith(f"/{wp_id}")
            ]

            # Calculate total logged time
            total_logged = 0.0
            entry_details = []
            
            for entry in wp_entries:
                hours_str = entry.get("hours", "PT0H")
                hours = parse_duration_to_hours(hours_str) or 0.0
                entry_id = entry.get("id")
                comment = entry.get("comment", {}).get("raw", "No description")
                spent_on = entry.get("spentOn", "Unknown date")
                user_name = entry.get("_links", {}).get("user", {}).get("title", "Unknown")
                
                entry_details.append({
                    "id": entry_id,
                    "hours": hours,
                    "comment": comment,
                    "date": spent_on,
                    "user": user_name
                })
                total_logged += hours

            # Validate new session hours
            if new_hours is not None:
                if new_hours <= 0:
                    return [TextContent(
                        type="text",
                        text="[ERROR] New session hours must be positive"
                    )]

            # Calculate total including new session
            total_with_new = total_logged
            if new_hours:
                total_with_new += new_hours

            # Round to 2 decimal places
            total_logged = round(total_logged, 2)
            total_with_new = round(total_with_new, 2)

            # Build output
            text = f"**⏱️ Time Calculation for WP #{wp_id}**\n\n"
            text += f"**Work Package:** {wp_name}\n"
            text += f"**Current Estimate:** {current_hours}h\n\n"

            text += "---\n\n"
            text += "**📊 Time Summary**\n\n"
            text += f"- Existing time entries: **{total_logged}h** ({len(wp_entries)} entries)\n"
            
            if new_hours:
                text += f"- New session: **{new_hours}h** ({new_desc})\n"
                text += f"- **Total time: {total_with_new}h**\n"
            else:
                text += f"- **Total logged: {total_logged}h**\n"

            # Breakdown
            if include_breakdown and wp_entries:
                text += "\n---\n\n"
                text += "**[INFO] Time Entry Breakdown**\n\n"
                for idx, entry in enumerate(entry_details, 1):
                    text += f"{idx}. **Entry #{entry['id']}** - {entry['hours']}h\n"
                    text += f"   - Date: {entry['date']}\n"
                    text += f"   - User: {entry['user']}\n"
                    text += f"   - Description: {entry['comment'][:100]}"
                    if len(entry['comment']) > 100:
                        text += "..."
                    text += "\n\n"

            # Comparison
            text += "---\n\n"
            text += "**🎯 Estimate Reconciliation**\n\n"
            
            comparison_total = total_with_new if new_hours else total_logged
            difference = comparison_total - current_hours
            
            if abs(difference) < 0.01:
                text += f"[OK] Estimate matches actual time: {current_hours}h\n"
            elif difference > 0:
                text += f"[WARNING] Actual time exceeds estimate by: {abs(difference):.2f}h\n"
                text += f"   Estimated: {current_hours}h → Actual: {comparison_total}h\n"
            else:
                text += f"ℹ️ Estimate is higher than actual by: {abs(difference):.2f}h\n"
                text += f"   Estimated: {current_hours}h → Actual: {comparison_total}h\n"

            # Update estimate if requested
            if update_estimate and abs(difference) > 0.01:
                try:
                    # Convert hours back to ISO8601 duration
                    new_estimate = hours_to_duration(comparison_total)
                    
                    if new_estimate is None:
                        text += f"\n[ERROR] **Failed to update estimate:** Invalid time value\n"
                    else:
                        update_data = {
                            "estimatedTime": new_estimate,
                            "lockVersion": wp_result.get("lockVersion")
                        }
                        
                        await self.client.update_work_package(wp_id, update_data)
                        
                        text += f"\n[SUCCESS] **Estimate updated:** {current_hours}h -> {comparison_total}h\n"
                    
                except Exception as e:
                    text += f"\n[ERROR] **Failed to update estimate:** {str(e)}\n"
                    logger.error(f"Failed to update WP {wp_id} estimate: {e}", exc_info=True)
            elif update_estimate:
                text += f"\nℹ️ No update needed - estimate already matches actual time\n"

            # Usage hints
            text += "\n---\n\n"
            text += "**💡 Usage Tips:**\n"
            text += "- Add `new_session_hours` to include time for current work\n"
            text += "- Set `update_estimate: true` to automatically update the work package\n"
            text += "- Use `include_breakdown: false` for summary only\n"

            if not update_estimate and abs(difference) > 0.01:
                text += f"\n\n**[ACTION] Quick Action:**\n"
                text += f"To update the estimate, call this tool again with `update_estimate: true`\n"

            return [TextContent(type="text", text=text)]

        except Exception as e:
            logger.error(f"Error calculating work time: {e}", exc_info=True)
            return [TextContent(
                type="text",
                text=f"[ERROR] Error calculating work time: {str(e)}"
            )]
