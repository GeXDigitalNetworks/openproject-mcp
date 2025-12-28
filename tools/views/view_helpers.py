"""Helper functions for view/query operations."""

import re
from typing import Dict, List, Optional, Tuple


def normalize_name(name: str) -> str:
    """Normalize name: lowercase, strip, collapse whitespace, remove special chars."""
    name = name.lower().strip()
    name = re.sub(r"\s+", " ", name)  # Collapse whitespace
    name = re.sub(r"[^\w\s-]", "", name)  # Remove special chars except dash
    return name


async def find_project_by_name(client, project_name: str) -> Optional[Dict]:
    """Find a project by name with fuzzy matching."""
    projects_result = await client.get_projects()
    projects = projects_result.get("_embedded", {}).get("elements", [])

    target_normalized = normalize_name(project_name)

    # 1. Try exact normalized match
    for p in projects:
        if normalize_name(p.get("name", "")) == target_normalized:
            return p

    # 2. Try partial normalized match (contains)
    for p in projects:
        if target_normalized in normalize_name(p.get("name", "")):
            return p

    # 3. Try reverse partial match (project name contains search term)
    for p in projects:
        project_normalized = normalize_name(p.get("name", ""))
        if project_normalized in target_normalized:
            return p

    return None


async def find_query_by_name(
    client, query_name: str, project_id: Optional[int] = None
) -> Optional[Dict]:
    """Find a query/view by name with fuzzy matching."""
    queries_result = await client.get_queries(project_id)
    queries = queries_result.get("_embedded", {}).get("elements", [])

    if not queries:
        return None

    # Search for matching query by name (case-insensitive)
    for q in queries:
        if q.get("name", "").lower() == query_name.lower():
            return q

    # Try partial match
    for q in queries:
        if query_name.lower() in q.get("name", "").lower():
            return q

    return None


def build_hierarchy(work_packages: List[Dict]) -> Tuple[List[Tuple[Dict, int]], Dict]:
    """
    Build hierarchical structure from work packages.

    Returns:
        Tuple of (ordered_work_packages, hierarchy_info) where:
        - ordered_work_packages is list of (work_package, depth) tuples
        - hierarchy_info contains parent_map and children_map
    """
    parent_map = {}  # wp_id -> parent_id
    children_map = {}  # parent_id -> [child_ids]
    wp_map = {}  # wp_id -> work package object

    for wp in work_packages:
        wp_id = wp.get("id")
        wp_map[wp_id] = wp

        parent_link = wp.get("_links", {}).get("parent", {}).get("href", "")
        if parent_link:
            parent_id = int(parent_link.split("/")[-1])
            parent_map[wp_id] = parent_id

            if parent_id not in children_map:
                children_map[parent_id] = []
            children_map[parent_id].append(wp_id)

    def build_ordered_hierarchy(wp_id, depth=0):
        """Recursively build list of (work_package, depth) tuples"""
        result = []
        if wp_id in wp_map:
            result.append((wp_map[wp_id], depth))
            # Add children recursively
            if wp_id in children_map:
                for child_id in children_map[wp_id]:
                    result.extend(build_ordered_hierarchy(child_id, depth + 1))
        return result

    # Find root work packages (those without parents in the current result set)
    root_ids = []
    for wp_id in wp_map.keys():
        if wp_id not in parent_map or parent_map[wp_id] not in wp_map:
            root_ids.append(wp_id)

    # Build ordered list maintaining hierarchy
    ordered_work_packages = []
    for root_id in root_ids:
        ordered_work_packages.extend(build_ordered_hierarchy(root_id, 0))

    return ordered_work_packages, {"parent_map": parent_map, "children_map": children_map}


COLUMN_MAPPING = {
    "id": "ID",
    "subject": "Subject",
    "type": "Type",
    "status": "Status",
    "priority": "Priority",
    "assignee": "Assignee",
    "author": "Author",
    "startDate": "Start Date",
    "dueDate": "Finish Date",
    "estimatedTime": "Work",
    "spentTime": "Spent",
    "percentageDone": "Progress (%)",
    "createdAt": "Created",
    "updatedAt": "Updated",
    "project": "Project",
    "description": "Description",
    "budget": "Budget",
    "costObject": "Budget",
}


def extract_column_value(wp: Dict, col_id: str, indent_level: int = 0) -> str:
    """Extract column value from work package."""
    if col_id == "id":
        return str(wp.get("id", ""))
    elif col_id == "subject":
        # Add indentation to subject for hierarchy visualization
        subject = wp.get("subject", "")
        if indent_level > 0:
            return "  " * indent_level + "↳ " + subject
        return subject
    elif col_id == "description":
        desc = wp.get("description", {})
        if isinstance(desc, dict):
            return desc.get("raw", "")
        return desc or ""
    elif col_id in ["startDate", "dueDate", "date"]:
        return wp.get(col_id, "")
    elif col_id == "percentageDone":
        return str(wp.get("percentageDone", 0))
    elif col_id in ["type", "status", "priority", "assignee", "author", "project"]:
        # Extract from embedded or links
        embedded = wp.get("_embedded", {})
        if col_id in embedded:
            return embedded[col_id].get("name", "") or embedded[col_id].get("title", "")
        # Try from _links
        links = wp.get("_links", {})
        if col_id in links:
            return links[col_id].get("title", "")
        return ""
    elif col_id in ["createdAt", "updatedAt"]:
        return wp.get(col_id, "")
    elif col_id in ["estimatedTime", "spentTime"]:
        time_val = wp.get(col_id, "")
        if time_val and "PT" in str(time_val):
            # Parse ISO duration PT8H to 8h
            return time_val.replace("PT", "").replace("H", "h")
        return time_val or ""
    elif col_id in ["budget", "costObject"]:
        # Budget might be in _links or _embedded
        embedded = wp.get("_embedded", {})
        links = wp.get("_links", {})

        # Check various possible locations for budget
        if "budget" in embedded:
            return embedded["budget"].get("name", "") or embedded["budget"].get("title", "")
        elif "budget" in links:
            return links["budget"].get("title", "")
        elif "costObject" in embedded:
            return embedded["costObject"].get("name", "") or embedded["costObject"].get("subject", "")
        elif "costObject" in links:
            return links["costObject"].get("title", "")
        return wp.get("budget", "") or wp.get("costObject", "")
    else:
        # Generic field access
        return str(wp.get(col_id, ""))
