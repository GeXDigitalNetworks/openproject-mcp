# Changelog

All notable changes to the OpenProject MCP Server will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

## [1.2.0] - 2024-12-27

### 🔄 Breaking Changes
- **Renamed tool**: `test_connection` → `manage_mcp` (Issue #13)
  - Tool now requires `action` parameter to specify operation
  - Migration: Use `{"action": "test_api_connection"}` for connection testing

### ✨ Added
- **manage_mcp** tool: Comprehensive MCP management operations (Issue #13)
  - Action `test_api_connection`: Test OpenProject API connection (replaces `test_connection`)
  - Action `show_mcp_info`: Display MCP metadata and version information
- **Metadata module** (`core/metadata.py`): Centralized MCP information
  - Dynamic version reading from package metadata
  - MCP name, organization, license, and release date information
  - Attribution to GeXDigital Networks and community contributions

### 📝 Migration Guide
Users should update their tool calls:
- **Old**: `test_connection` with no arguments
- **New**: `manage_mcp` with `{"action": "test_api_connection"}`

### 🎉 Enhancements
- Better organization of MCP management functionality
- Improved discoverability of MCP version and attribution
- Dynamic version reading ensures accuracy

## [1.1.3] - 2025-12-26

### Added
- **calculate_work_time** tool: Calculate total time spent on work packages with reconciliation (Issue #10)
  - Fetch and sum existing time entries for a work package
  - Add new session hours to calculation
  - Display detailed breakdown of all time entries
  - Compare estimated vs actual time with difference reporting
  - Optionally update work package estimated time to match actual
  - Rich formatted output with usage hints and quick actions

## [1.1.2] - 2025-12-26

### Added
- **list_views** tool: Discover available queries/views with flexible filtering (Issue #11)
  - Filter by project (ID or name with fuzzy matching)
  - Search by view name pattern (client-side)
  - Filter by visibility (public/private)
  - Filter by update date (ISO 8601 format)
  - Pagination support (up to 100 per page)
  - Global queries support (include/exclude option)
  - Rich output formatting with usage hints
- Enhanced `get_queries()` method in OpenProjectClient with advanced filtering and pagination

## [1.1.0] - 2025-12-25

### Changed
- **BREAKING:** Renamed all 48 tools to remove `mcp_openproject_` prefix for cleaner API
  - Example: `mcp_openproject_list_projects` → `list_projects`
  - See [Migration Guide](docs/migration/MIGRATION_TO_1.1.md) for complete mapping
- **Architecture:** Migrated from monolithic to modular design
  - 96.9% code reduction (from 63 lines to 2 lines per tool)
  - Tools organized by functional domain in separate directories
  - Dynamic tool discovery system with performance monitoring
- **Performance:** Tool discovery now completes in 110ms (78% faster than 500ms target)
- **Error Handling:** Improved user-friendly error messages with context

### Added
- Dynamic tool discovery with automatic registration
- Performance monitoring: discovery time logging and execution overhead tracking
- User management tools: `list_users`, `get_user` methods
- Comprehensive test suite (48/48 tools tested, 91.7% success rate)
- Detailed documentation:
  - [Tools Reference](docs/tools.md) - Complete catalog of 48 tools
  - [Architecture Guide](docs/architecture.md) - System design and patterns
  - [Migration Guide](docs/migration/MIGRATION_TO_1.1.md) - Upgrade instructions

### Fixed
- **Issue #1:** Parent/child relationship validation now prevents circular dependencies
- **Issue #2:** 404 errors now return helpful messages with resource IDs
- **Issue #3:** Relation constraint validation prevents duplicate/conflicting relations
- **Issue #4:** Time entry activities tool gracefully handles 404 with workaround
- **Issue #7:** Budget module tool provides clear message when unavailable

### Known Issues
- **Time Entry Activities API:** Endpoint returns 404 in some OpenProject versions (workaround provided with common activity IDs)
- **Budget Module:** Project-specific feature, unavailable on projects without module enabled

## [1.0.0] - 2024-XX-XX

### Added
- Initial release with 47 tools
- OpenProject API v3 integration
- Project management operations
- Work package CRUD operations
- Time tracking
- Comment management
- User and role management
- Membership management
- Query/view system with Excel export
- SSL and proxy support

---

Copyright (c) 2026 GeXDigital Networks and Contributors
Licensed under the MIT License.

Made with ❤️ by the Community and GeXDigital Networks.
