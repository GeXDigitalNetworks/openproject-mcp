#!/usr/bin/env python3
"""
Cleanup Test Data - Removes test resources created during testing.

This script deletes:
- Test projects
- Test work packages  
- Test memberships
- Other test resources
"""

import asyncio
import json
import sys
from pathlib import Path
from datetime import datetime

# Add project root to path
project_root = Path(__file__).parent.parent.parent
sys.path.insert(0, str(project_root))

from mcp_invoker import MCPInvoker


class TestDataCleanup:
    """Clean up test data after regression testing."""
    
    def __init__(self):
        """Initialize cleanup."""
        self.invoker = MCPInvoker()
        self.resources_file = Path(__file__).parent / "test_resources.json"
        self.created_resources = None
    
    def load_resources(self) -> bool:
        """Load created resource IDs."""
        if not self.resources_file.exists():
            print(f"❌ Resource file not found: {self.resources_file}")
            return False
        
        with open(self.resources_file) as f:
            self.created_resources = json.load(f)
        
        return True
    
    async def cleanup_all(self):
        """Clean up all test data."""
        print("=" * 60)
        print("OPENPROJECT MCP TEST DATA CLEANUP")
        print("=" * 60)
        print(f"Timestamp: {datetime.now().isoformat()}")
        print()
        
        if not self.load_resources():
            return False
        
        # Clean up relations
        if self.created_resources.get("relations"):
            print("1. Deleting test relations...")
            for relation_id in self.created_resources["relations"]:
                result = await self.invoker.invoke_tool("delete_work_package_relation", {
                    "relation_id": relation_id
                })
                status = "✅" if result["status"] == "pass" else "⚠️"
                print(f"   {status} Relation {relation_id}")
            print()
        
        # Clean up time entries
        if self.created_resources.get("time_entries"):
            print("2. Deleting test time entries...")
            for entry_id in self.created_resources["time_entries"]:
                result = await self.invoker.invoke_tool("delete_time_entry", {
                    "time_entry_id": entry_id
                })
                status = "✅" if result["status"] == "pass" else "⚠️"
                print(f"   {status} Time entry {entry_id}")
            print()
        
        # Clean up memberships
        if self.created_resources.get("memberships"):
            print("3. Deleting test memberships...")
            for membership_id in self.created_resources["memberships"]:
                result = await self.invoker.invoke_tool("delete_membership", {
                    "membership_id": membership_id
                })
                status = "✅" if result["status"] == "pass" else "⚠️"
                print(f"   {status} Membership {membership_id}")
            print()
        
        # Clean up work packages (cascade deletes comments)
        if self.created_resources.get("work_packages"):
            print("4. Deleting test work packages...")
            for wp_id in self.created_resources["work_packages"]:
                result = await self.invoker.invoke_tool("delete_work_package", {
                    "work_package_id": wp_id
                })
                status = "✅" if result["status"] == "pass" else "⚠️"
                print(f"   {status} Work package {wp_id}")
            print()
        
        # Clean up projects (cascade deletes everything else)
        if self.created_resources.get("projects"):
            print("5. Deleting test projects...")
            for project_id in self.created_resources["projects"]:
                result = await self.invoker.invoke_tool("delete_project", {
                    "project_id": project_id
                })
                status = "✅" if result["status"] == "pass" else "⚠️"
                print(f"   {status} Project {project_id}")
            print()
        
        # Remove resource file
        print("6. Removing resource file...")
        self.resources_file.unlink()
        print(f"   ✅ Deleted {self.resources_file}")
        print()
        
        # Summary
        print("=" * 60)
        print("CLEANUP COMPLETE")
        print("=" * 60)
        print("All test resources have been removed.")
        print()
        
        return True


async def main():
    """Run test data cleanup."""
    cleanup = TestDataCleanup()
    success = await cleanup.cleanup_all()
    sys.exit(0 if success else 1)


if __name__ == "__main__":
    asyncio.run(main())
