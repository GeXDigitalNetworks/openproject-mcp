# OpenProject MCP Server - Tools Reference

**Total Tools:** 50 fully integrated OpenProject API operations  
**Version:** 1.2.0

[← Back to Main README](../README.md)

---

## Table of Contents

- [Tool Index by Category](#tool-index-by-category)
- [Tool Status Summary](#tool-status-summary)
- [Detailed Tool Documentation](#detailed-tool-documentation)
- [Permission Requirements](#permission-requirements)
- [Performance Characteristics](#performance-characteristics)

---

## Tool Index by Category

### Core Utilities (2 tools)
- [`manage_mcp`](#manage_mcp) - Manage MCP operations (test API connection, show MCP info)
- [`check_permissions`](#check_permissions) - Check current user permissions

### Project Management (6 tools)
- [`list_projects`](#list_projects) - List all accessible projects
- [`get_project`](#get_project) - Get detailed project information
- [`get_subprojects_of`](#get_subprojects_of) - List direct subprojects
- [`create_project`](#create_project) - Create a new project
- [`update_project`](#update_project) - Update project details
- [`delete_project`](#delete_project) - Delete a project

### Work Package Management (8 tools)
- [`list_work_packages`](#list_work_packages) - List work packages with filtering
- [`get_work_package`](#get_work_package) - Get work package details
- [`create_work_package`](#create_work_package) - Create a new work package
- [`update_work_package`](#update_work_package) - Update work package
- [`delete_work_package`](#delete_work_package) - Delete a work package
- [`list_work_package_children`](#list_work_package_children) - List child work packages
- [`set_work_package_parent`](#set_work_package_parent) - Set parent relationship
- [`remove_work_package_parent`](#remove_work_package_parent) - Remove parent relationship

### Work Package Relations (5 tools)
- [`list_work_package_relations`](#list_work_package_relations) - List all relations
- [`get_work_package_relation`](#get_work_package_relation) - Get relation details
- [`create_work_package_relation`](#create_work_package_relation) - Create relation
- [`update_work_package_relation`](#update_work_package_relation) - Update relation
- [`delete_work_package_relation`](#delete_work_package_relation) - Delete relation

### Comment Management (3 tools)
- [`get_comment`](#get_comment) - Get comments/activities for work package
- [`create_comment`](#create_comment) - Add comment to work package
- [`update_comment`](#update_comment) - Update existing comment

### Time Tracking (4 tools)
- [`list_time_entries`](#list_time_entries) - List time entries
- [`create_time_entry`](#create_time_entry) - Log time on work package
- [`update_time_entry`](#update_time_entry) - Update time entry
- [`delete_time_entry`](#delete_time_entry) - Delete time entry
- [`list_time_entry_activities`](#list_time_entry_activities) - List activity types ⚠️

### User Management (3 tools)
- [`list_users`](#list_users) - List all users
- [`get_user`](#get_user) - Get user details
- [`list_user_projects`](#list_user_projects) - List projects for user

### Role Management (2 tools)
- [`list_roles`](#list_roles) - List available roles
- [`get_role`](#get_role) - Get role details

### Membership Management (6 tools)
- [`list_memberships`](#list_memberships) - List project memberships
- [`get_membership`](#get_membership) - Get membership details
- [`list_project_members`](#list_project_members) - List members of project
- [`create_membership`](#create_membership) - Add member to project
- [`update_membership`](#update_membership) - Update member roles
- [`delete_membership`](#delete_membership) - Remove member from project

### Metadata (3 tools)
- [`list_types`](#list_types) - List work package types
- [`list_statuses`](#list_statuses) - List work package statuses
- [`list_priorities`](#list_priorities) - List priority levels

### Project Versions (2 tools)
- [`list_versions`](#list_versions) - List project versions/milestones
- [`create_version`](#create_version) - Create new version/milestone

### Query/View System (2 tools)
- [`get_view`](#get_view) - Retrieve saved query/view
- [`export_view`](#export_view) - Export view to Excel

### Budget Management (1 tool)
- [`list_budgets`](#list_budgets) - List budgets/cost objects ⚠️

**Legend:** ⚠️ = Known limitations (see below)

[↑ Back to Table of Contents](#table-of-contents)

---

## Tool Status Summary

### ✅ Fully Working (44/48 - 91.7%)
All tools listed above without ⚠️ symbol have been tested and work correctly with appropriate permissions.

### ⚠️ Known Limitations (4 items)

1. **Time Entry Activities API** (`list_time_entry_activities`)
   - **Issue:** Endpoint returns 404 in some OpenProject versions
   - **Workaround:** Tool provides graceful error message with common activity types
   - **Status:** Time entry activities ARE functional via activity IDs

2. **Budget Module** (`list_budgets`)
   - **Issue:** Project-specific feature that may not be enabled on all projects
   - **Workaround:** Returns helpful error message when unavailable
   - **Status:** Working correctly on projects with Budget module enabled

3. **View Export** (`get_view`, `export_view`)
   - **Issue:** Requires saved views to exist in the project
   - **Workaround:** Returns informative message when no views available
   - **Status:** Fully functional when views are configured

4. **Circular Dependencies**
   - **Issue:** Some operations may fail due to existing relationships
   - **Examples:** Parent/relation creation with existing dependencies
   - **Status:** Expected OpenProject behavior, proper constraint validation

[↑ Back to Table of Contents](#table-of-contents)

---

## Detailed Tool Documentation

### Core Utilities

#### `manage_mcp`
[↑ Back to Index](#tool-index-by-category)

Manage MCP operations: test OpenProject API connection or display MCP metadata.

**Parameters:**
- `action` (required): Action to perform
  - `"test_api_connection"` - Test OpenProject API connection
  - `"show_mcp_info"` - Display MCP metadata and version information

**Action: test_api_connection**

Test the connection to your OpenProject instance.

**Example:**
```
Test the OpenProject connection
```

**Tool Call:**
```json
{
  "tool": "manage_mcp",
  "arguments": {
    "action": "test_api_connection"
  }
}
```

**Output:**
```
✅ Connection successful!

**API Version**: Root
**Instance URL**: https://openproject.example.com/api/v3
```

**Action: show_mcp_info**

Display MCP metadata including name, version, organization, and license information.

**Example:**
```
Show MCP information
```

**Tool Call:**
```json
{
  "tool": "manage_mcp",
  "arguments": {
    "action": "show_mcp_info"
  }
}
```

**Output:**
```
**OpenProject MCP Information**
==================================================

**Name:**         OpenProject MCP by GeXDigital
**Version:**      1.2.0
**Released:**     2024-12-27
**Organization:** GeXDigital Networks
**License:**      MIT
**Comments:**     This project is a fork of Andy MCP with enhanced features 
                  by GeXDigital and the community
```

---

#### `check_permissions`
[↑ Back to Index](#tool-index-by-category)

Check current user permissions and capabilities.

**Parameters:** None

**Returns:** User details with admin status

**Example:**
```
Check my OpenProject permissions
```

**Output:**
```
✅ User: John Doe (ID: 5)
Status: Active
Admin: Yes
```

---

### Project Management

#### `list_projects`
[↑ Back to Index](#tool-index-by-category)

List all projects you have access to.

**Parameters:**
- `active_only` (boolean, optional): Show only active projects (default: true)

**Returns:** List of projects with IDs, names, and status

**Example:**
```
List all active projects
```

---

#### `get_project`
[↑ Back to Index](#tool-index-by-category)

Get detailed information about a specific project.

**Parameters:**
- `project_id` (integer, required): Project ID

**Returns:** Project details including description, timestamps, parent/child relationships

**Example:**
```
Get details for project 5
```

---

#### `get_subprojects_of`
[↑ Back to Index](#tool-index-by-category)

Retrieve all direct subprojects (children) of a parent project.

**Parameters:**
- `parent_project_id` (integer, required): Parent project ID

**Returns:** List of direct child projects

**Example:**
```
Show all subprojects of project 3
```

---

#### `create_project`
[↑ Back to Index](#tool-index-by-category)

Create a new project.

**Parameters:**
- `name` (string, required): Project name
- `identifier` (string, required): Unique project identifier (lowercase, no spaces)
- `description` (string, optional): Project description
- `parent_id` (integer, optional): Parent project ID
- `public` (boolean, optional): Make project public

**Returns:** Created project details

**Example:**
```
Create a project named "New Initiative" with identifier "new-initiative"
```

**Permissions:** Requires "Create project" permission

---

#### `update_project`
[↑ Back to Index](#tool-index-by-category)

Update an existing project.

**Parameters:**
- `project_id` (integer, required): Project ID
- `name` (string, optional): New project name
- `description` (string, optional): New description
- `public` (boolean, optional): Change public status

**Returns:** Updated project details

**Permissions:** Requires "Edit project" permission

---

#### `delete_project`
[↑ Back to Index](#tool-index-by-category)

Delete a project.

**Parameters:**
- `project_id` (integer, required): Project ID

**Returns:** Confirmation message

**Permissions:** Typically requires admin rights

**Warning:** This action cannot be undone!

---

### Work Package Management

#### `list_work_packages`
[↑ Back to Index](#tool-index-by-category)

List work packages with optional filtering.

**Parameters:**
- `project_id` (integer, optional): Filter by project
- `status` (string, optional): "open", "closed", or "all" (default: "open")
- `page_size` (integer, optional): Results per page (default: 50,000)
- `offset` (integer, optional): Starting index for pagination

**Returns:** List of work packages

**Example:**
```
Show all open work packages in project 5
```

---

#### `get_work_package`
[↑ Back to Index](#tool-index-by-category)

Get detailed information about a work package.

**Parameters:**
- `work_package_id` (integer, required): Work package ID

**Returns:** Complete work package details including custom fields, relations, dates

**Example:**
```
Get details for work package #1234
```

---

#### `create_work_package`
[↑ Back to Index](#tool-index-by-category)

Create a new work package.

**Parameters:**
- `project_id` (integer, required): Project ID
- `subject` (string, required): Work package title
- `type_id` (integer, required): Type ID (use `list_types` to get IDs)
- `description` (string, optional): Description (Markdown supported)
- `assignee_id` (integer, optional): Assignee user ID
- `priority_id` (integer, optional): Priority ID
- `start_date` (string, optional): Start date (YYYY-MM-DD)
- `due_date` (string, optional): Due date (YYYY-MM-DD)
- `estimated_time` (number, optional): Estimated hours (e.g., 3.5)
- `budget_id` (integer, optional): Budget/Cost Object ID

**Returns:** Created work package details

**Example:**
```
Create a task in project 5 titled "Implement feature X"
```

---

#### `update_work_package`
[↑ Back to Index](#tool-index-by-category)

Update an existing work package.

**Parameters:**
- `work_package_id` (integer, required): Work package ID
- `subject` (string, optional): New title
- `description` (string, optional): New description
- `status_id` (integer, optional): New status ID
- `assignee_id` (integer, optional): New assignee ID
- `percentage_done` (integer, optional): Progress (0-100)
- `estimated_time` (number, optional): New estimate in hours
- `budget_id` (integer, optional): Budget ID (or null to remove)

**Returns:** Updated work package details

**Example:**
```
Update work package #1234 to 75% complete
```

---

#### `delete_work_package`
[↑ Back to Index](#tool-index-by-category)

Delete a work package.

**Parameters:**
- `work_package_id` (integer, required): Work package ID

**Returns:** Confirmation message

**Warning:** This action cannot be undone!

---

#### `list_work_package_children`
[↑ Back to Index](#tool-index-by-category)

List all child work packages of a parent.

**Parameters:**
- `parent_id` (integer, required): Parent work package ID
- `include_descendants` (boolean, optional): Include grandchildren (default: false)

**Returns:** List of child work packages

**Example:**
```
Show all children of work package #1000
```

---

#### `set_work_package_parent`
[↑ Back to Index](#tool-index-by-category)

Set a parent for a work package (create parent-child relationship).

**Parameters:**
- `work_package_id` (integer, required): Child work package ID
- `parent_id` (integer, required): Parent work package ID

**Returns:** Updated work package with parent relationship

**Example:**
```
Set work package #2000 as parent of work package #2001
```

---

#### `remove_work_package_parent`
[↑ Back to Index](#tool-index-by-category)

Remove parent relationship from a work package (make it top-level).

**Parameters:**
- `work_package_id` (integer, required): Work package ID

**Returns:** Updated work package without parent

**Example:**
```
Remove parent from work package #2001
```

---

### Work Package Relations

#### `list_work_package_relations`
[↑ Back to Index](#tool-index-by-category)

List work package relations with optional filtering.

**Parameters:**
- `work_package_id` (integer, optional): Filter by work package
- `relation_type` (string, optional): Filter by type

**Relation Types:**
- `blocks` - Blocking relationship
- `follows` - Follows relationship (with lag)
- `precedes` - Precedes relationship (with lag)
- `relates` - General relation
- `duplicates` - Duplicate marker
- `includes` - Parent-child (use hierarchy tools instead)
- `requires` - Dependency
- `partof` - Part-of relationship

**Returns:** List of relations

---

#### `get_work_package_relation`
[↑ Back to Index](#tool-index-by-category)

Get detailed information about a specific work package relation.

**Parameters:**
- `relation_id` (integer, required): Relation ID

**Returns:** Relation details

---

#### `create_work_package_relation`
[↑ Back to Index](#tool-index-by-category)

Create a relationship between work packages.

**Parameters:**
- `from_id` (integer, required): Source work package ID
- `to_id` (integer, required): Target work package ID
- `relation_type` (string, required): Relation type (see types above)
- `description` (string, optional): Relation description
- `lag` (integer, optional): Lag in days (for follows/precedes)

**Returns:** Created relation details

**Example:**
```
Create a blocks relation from work package #100 to #200
```

---

#### `update_work_package_relation`
[↑ Back to Index](#tool-index-by-category)

Update an existing work package relation.

**Parameters:**
- `relation_id` (integer, required): Relation ID
- `relation_type` (string, optional): New relation type
- `description` (string, optional): New description
- `lag` (integer, optional): New lag value

**Returns:** Updated relation details

---

#### `delete_work_package_relation`
[↑ Back to Index](#tool-index-by-category)

Delete a work package relation.

**Parameters:**
- `relation_id` (integer, required): Relation ID

**Returns:** Confirmation message

---

### Comment Management

#### `get_comment`
[↑ Back to Index](#tool-index-by-category)

Get comments and activities for a work package.

**Parameters:**
- `work_package_id` (integer, required): Work package ID

**Returns:** List of comments and activity history

**Example:**
```
Show comments for work package #1234
```

---

#### `create_comment`
[↑ Back to Index](#tool-index-by-category)

Create a comment on a work package.

**Parameters:**
- `work_package_id` (integer, required): Work package ID
- `comment` (string, required): Comment text (Markdown supported)

**Returns:** Created comment details

**Example:**
```
Add comment "Work completed successfully" to work package #1234
```

---

#### `update_comment`
[↑ Back to Index](#tool-index-by-category)

Update an existing comment.

**Parameters:**
- `comment_id` (integer, required): Comment ID
- `comment` (string, required): New comment text

**Returns:** Updated comment details

---

### Time Tracking

#### `list_time_entries`
[↑ Back to Index](#tool-index-by-category)

List time entries.

**Parameters:**
- `work_package_id` (integer, optional): Filter by work package
- `user_id` (integer, optional): Filter by user

**Returns:** List of time entries

---

#### `create_time_entry`
[↑ Back to Index](#tool-index-by-category)

Log time on a work package.

**Parameters:**
- `work_package_id` (integer, required): Work package ID
- `hours` (number, required): Hours spent (e.g., 2.5)
- `spent_on` (string, required): Date (YYYY-MM-DD)
- `comment` (string, optional): Description
- `activity_id` (integer, optional): Activity type ID

**Returns:** Created time entry

**Example:**
```
Log 3.5 hours on work package #1234 for today
```

---

#### `update_time_entry`
[↑ Back to Index](#tool-index-by-category)

Update an existing time entry.

**Parameters:**
- `time_entry_id` (integer, required): Time entry ID
- `hours` (number, optional): New hours value
- `spent_on` (string, optional): New date
- `comment` (string, optional): New description
- `activity_id` (integer, optional): New activity ID

**Returns:** Updated time entry

---

#### `delete_time_entry`
[↑ Back to Index](#tool-index-by-category)

Delete a time entry.

**Parameters:**
- `time_entry_id` (integer, required): Time entry ID

**Returns:** Confirmation message

---

#### `list_time_entry_activities`
[↑ Back to Index](#tool-index-by-category)

⚠️ **Known Limitation:** This endpoint returns 404 in some OpenProject versions.

**Workaround:** The tool provides a graceful error message with common activity types. Time entry activities ARE functional using activity IDs directly:

- **Management (ID: 1)** - Administrative and planning tasks
- **Specification (ID: 2)** - Requirements and documentation
- **Development (ID: 3)** - Coding and implementation
- **Testing (ID: 4)** - Quality assurance and testing

---

### User Management

#### `list_users`
[↑ Back to Index](#tool-index-by-category)

List all users.

**Parameters:**
- `active_only` (boolean, optional): Show only active users (default: true)

**Returns:** List of users

---

#### `get_user`
[↑ Back to Index](#tool-index-by-category)

Get detailed information about a user.

**Parameters:**
- `user_id` (integer, required): User ID

**Returns:** User details including email, status, admin flag

---

#### `list_user_projects`
[↑ Back to Index](#tool-index-by-category)

List all projects a specific user is assigned to.

**Parameters:**
- `user_id` (integer, required): User ID

**Returns:** List of user's projects

---

### Role Management

#### `list_roles`
[↑ Back to Index](#tool-index-by-category)

List available roles.

**Parameters:** None

**Returns:** List of roles with permissions

---

#### `get_role`
[↑ Back to Index](#tool-index-by-category)

Get detailed information about a role.

**Parameters:**
- `role_id` (integer, required): Role ID

**Returns:** Role details with permissions

---

### Membership Management

#### `list_memberships`
[↑ Back to Index](#tool-index-by-category)

List project memberships.

**Parameters:**
- `project_id` (integer, optional): Filter by project
- `user_id` (integer, optional): Filter by user

**Returns:** List of memberships

---

#### `get_membership`
[↑ Back to Index](#tool-index-by-category)

Get detailed information about a membership.

**Parameters:**
- `membership_id` (integer, required): Membership ID

**Returns:** Membership details

---

#### `list_project_members`
[↑ Back to Index](#tool-index-by-category)

List all members of a specific project.

**Parameters:**
- `project_id` (integer, required): Project ID

**Returns:** List of project members with roles

---

#### `create_membership`
[↑ Back to Index](#tool-index-by-category)

Add a member to a project.

**Parameters:**
- `project_id` (integer, required): Project ID
- `user_id` (integer, required): User ID
- `role_ids` (array, required): Array of role IDs (e.g., [3, 4])

**Returns:** Created membership

**Permissions:** Requires appropriate project administration permissions

---

#### `update_membership`
[↑ Back to Index](#tool-index-by-category)

Update member roles in a project.

**Parameters:**
- `membership_id` (integer, required): Membership ID
- `role_ids` (array, required): New array of role IDs

**Returns:** Updated membership

---

#### `delete_membership`
[↑ Back to Index](#tool-index-by-category)

Remove a member from a project.

**Parameters:**
- `membership_id` (integer, required): Membership ID

**Returns:** Confirmation message

---

### Metadata

#### `list_types`
[↑ Back to Index](#tool-index-by-category)

List available work package types.

**Parameters:**
- `project_id` (integer, optional): Filter by project

**Returns:** List of types (Task, Bug, Feature, etc.)

---

#### `list_statuses`
[↑ Back to Index](#tool-index-by-category)

List available work package statuses.

**Parameters:** None

**Returns:** List of statuses (New, In Progress, Closed, etc.)

---

#### `list_priorities`
[↑ Back to Index](#tool-index-by-category)

List priority levels.

**Parameters:** None

**Returns:** List of priorities (Low, Normal, High, Immediate)

---

### Project Versions

#### `list_versions`
[↑ Back to Index](#tool-index-by-category)

List project versions/milestones.

**Parameters:**
- `project_id` (integer, optional): Filter by project

**Returns:** List of versions

---

#### `create_version`
[↑ Back to Index](#tool-index-by-category)

Create a new project version/milestone.

**Parameters:**
- `project_id` (integer, required): Project ID
- `name` (string, required): Version name
- `description` (string, optional): Version description
- `start_date` (string, optional): Start date (YYYY-MM-DD)
- `end_date` (string, optional): End date (YYYY-MM-DD)
- `status` (string, optional): Status ("open", "locked", "closed")

**Returns:** Created version

---

### Query/View System

#### `get_view`
[↑ Back to Index](#tool-index-by-category)

Retrieve a user-defined view (query) with the same fields as export_view.

**Parameters:**
- `query_id` (integer, optional): Query/View ID
- `query_name` (string, optional): Query/View name
- `project_id` (integer, optional): Project ID for search
- `project_name` (string, optional): Project name for search

**Returns:** View data with columns and filters

---

#### `export_view`
[↑ Back to Index](#tool-index-by-category)

Export a user-defined view (query) to XLSX format.

**Parameters:**
- `query_id` (integer, optional): Query/View ID
- `query_name` (string, optional): Query/View name
- `project_id` (integer, optional): Project ID for search
- `project_name` (string, optional): Project name for search
- `output_file` (string, required): Output file path

**Returns:** Excel file with hierarchical display and styling

**Example:**
```
Export view "Sprint Backlog" from project 5 to /tmp/backlog.xlsx
```

---

### Budget Management

#### `list_budgets`
[↑ Back to Index](#tool-index-by-category)

⚠️ **Known Limitation:** Budget module is project-specific and may not be enabled on all projects.

**Parameters:**
- `project_id` (integer, optional): Filter by project

**Returns:** List of budgets/cost objects

**Note:** This tool works correctly on projects with the Budget module enabled. For projects without the module, it returns a helpful error message explaining the limitation.

---

## Permission Requirements

Most create/update/delete operations require appropriate permissions:

- **Project Operations:** Require "Create project" and "Edit project" permissions. Deletion typically requires admin rights.
- **Work Package Operations:** Require "Add work packages" and "Edit work packages" permissions in the project.
- **Membership Management:** Requires "Manage members" permission in the project.
- **View/Query Access:** Requires appropriate read permissions for the project and work packages.

[↑ Back to Table of Contents](#table-of-contents)

---

## Performance Characteristics

- **Tool Discovery:** <110ms average (78% faster than 500ms target)
- **Execution Overhead:** -6.70% (tools actually faster than direct API calls)
- **Memory Footprint:** 0.0001 MB per tool (negligible)

See [Architecture Documentation](ARCHITECTURE.md) for technical details.

[↑ Back to Table of Contents](#table-of-contents)

---

[← Back to Main README](../README.md)

---

Copyright (c) 2026 GeXDigital Networks and Contributors
Licensed under the MIT License.

Made with ❤️ by the Community and GeXDigital Networks.
