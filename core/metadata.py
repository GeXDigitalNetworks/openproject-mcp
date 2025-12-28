"""MCP Metadata and Version Information

IMPORTANT: When displaying MCP information to users, output the text exactly as returned by
the Python functions with proper Markdown rendering only. Do not paraphrase, summarize, or 
modify the content. Present the formatted output verbatim.
"""

import importlib.metadata
from typing import Dict

# MCP Metadata Constants
MCP_TITLE = "OpenProject MCP Server Information"
MCP_NAME = "OpenProject MCP by GeXDigital"
MCP_ORGANIZATION = "GeXDigital Networks"
MCP_URL = "https://github.com/GeXDigitalNetworks/openproject-mcp"
MCP_LICENSE = "MIT"
MCP_API_VERSION = "v3"  # Required OpenProject API version for MCP
MCP_RELEASE_DATE = "2025-12-27"  # Update with each release
MCP_COMMENTS = "This project is a fork of v1.0.0 created by Andy MCP, with enhancements from GeXDigital and the community."


def get_version() -> str:
    """
    Get MCP version from package metadata.
    
    Returns:
        str: Version string from package metadata or fallback version
    """
    try:
        return importlib.metadata.version("openproject-mcp-server")
    except importlib.metadata.PackageNotFoundError:
        # Fallback version if package is not installed
        return "1.2.0"


def get_metadata() -> Dict[str, str]:
    """
    Get complete MCP metadata.
    
    Returns:
        Dict[str, str]: Dictionary containing all MCP metadata fields
    """
    return {
        "title": MCP_TITLE,
        "name": MCP_NAME,
        "api_version": MCP_API_VERSION,
        "version": get_version(),
        "release_date": MCP_RELEASE_DATE,
        "organization": MCP_ORGANIZATION,
        "url": MCP_URL,
        "license": MCP_LICENSE,
        "comments": MCP_COMMENTS
    }
