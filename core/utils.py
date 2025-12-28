"""Shared utilities for OpenProject MCP Server"""

import logging
from typing import Optional

logger = logging.getLogger(__name__)


def parse_duration_to_hours(duration_str: Optional[str]) -> Optional[float]:
    """
    Convert ISO 8601 duration format to hours (decimal).
    
    Examples:
        "PT3H" -> 3.0
        "PT1H30M" -> 1.5
        "PT30M" -> 0.5
        "PT2H15M" -> 2.25
        None -> None
    
    Args:
        duration_str: ISO 8601 duration string (e.g., "PT3H")
    
    Returns:
        Hours as float, or None if input is None/invalid
    """
    if not duration_str or not duration_str.startswith('PT'):
        return None
    
    try:
        # Remove 'PT' prefix
        duration_str = duration_str[2:]
        
        hours = 0.0
        minutes = 0.0
        
        # Parse hours
        if 'H' in duration_str:
            h_idx = duration_str.index('H')
            hours = float(duration_str[:h_idx])
            duration_str = duration_str[h_idx+1:]
        
        # Parse minutes
        if 'M' in duration_str:
            m_idx = duration_str.index('M')
            minutes = float(duration_str[:m_idx])
        
        return hours + (minutes / 60.0)
    except (ValueError, IndexError):
        return None


def hours_to_duration(hours: Optional[float]) -> Optional[str]:
    """
    Convert hours (decimal) to ISO 8601 duration format.
    
    Examples:
        3.0 -> "PT3H"
        1.5 -> "PT1H30M"
        0.5 -> "PT30M"
        2.25 -> "PT2H15M"
        None -> None
    
    Args:
        hours: Hours as float
    
    Returns:
        ISO 8601 duration string, or None if input is None
    """
    if hours is None or hours <= 0:
        return None
    
    whole_hours = int(hours)
    remaining_minutes = int((hours - whole_hours) * 60)
    
    if whole_hours > 0 and remaining_minutes > 0:
        return f"PT{whole_hours}H{remaining_minutes}M"
    elif whole_hours > 0:
        return f"PT{whole_hours}H"
    elif remaining_minutes > 0:
        return f"PT{remaining_minutes}M"
    return None


def extract_budget(work_package: dict) -> dict:
    """
    Extract budget information from work package response.
    Checks both 'budget' and 'costObject' for compatibility.
    
    Args:
        work_package: Work package data from API
    
    Returns:
        Dict with 'id' and 'name' keys, or empty dict if no budget
    """
    links = work_package.get('_links', {})
    
    # Try 'budget' first (standard field name), then 'costObject' (alternative)
    budget_link = links.get('budget') or links.get('costObject')
    
    if budget_link and budget_link != {'href': None}:  # Not null
        budget_id = None
        # Extract ID from href: "/api/v3/budgets/12" -> 12
        href = budget_link.get('href', '')
        if href:
            try:
                budget_id = int(href.split('/')[-1])
            except (ValueError, IndexError):
                pass
        
        return {
            'id': budget_id,
            'name': budget_link.get('title', '')
        }
    
    return {'id': None, 'name': None}
