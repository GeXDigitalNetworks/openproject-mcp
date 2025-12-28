#!/usr/bin/env python3
"""
Setup Test Data - Creates required test resources for regression testing.

This script creates:
- Test project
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


class TestDataSetup:
    """Set up test data for regression testing."""
    
    def __init__(self, config_path: str = None):
        """Initialize setup with config."""
        if config_path is None:
            config_path = Path(__file__).parent / "test_config.json"
        
        with open(config_path) as f:
            self.config = json.load(f)
        
        self.invoker = MCPInvoker()
        self.created_resources = {
            "projects": [],
            "work_packages": [],
            "memberships": [],
            "comments": [],
            "time_entries": [],
            "versions": [],
            "relations": []
        }
    
    async def setup_all(self):
        """Set up all test data."""
        print("=" * 60)
        print("OPENPROJECT MCP TEST DATA SETUP")
        print("=" * 60)
        print(f"Timestamp: {datetime.now().isoformat()}")
        print()
        
        # Test connection first
        print("1. Testing connection...")
        result = await self.invoker.invoke_tool("manage_mcp", {"action": "test_api_connection"})
        if result["status"] != "pass":
            print(f"   ❌ Connection failed: {result['error']}")
            return False
        print("   ✅ Connection successful")
        print()
        
        # Create test project
        print("2. Creating test project...")
        project_config = self.config["test_resources"]["project"]
        result = await self.invoker.invoke_tool("create_project", {
            "name": project_config["name"],
            "identifier": project_config["identifier"]
        })
        
        if result["status"] == "pass":
            project_id = result["output"]["id"]
            self.created_resources["projects"].append(project_id)
            print(f"   ✅ Project created: ID={project_id}")
            print(f"      Name: {project_config['name']}")
            print(f"      Identifier: {project_config['identifier']}")
        else:
            print(f"   ❌ Project creation failed: {result['error']}")
            return False
        print()
        
        # Create test work packages
        print("3. Creating test work packages...")
        wp_config = self.config["test_resources"]["work_package"]
        
        # Create parent work package
        result = await self.invoker.invoke_tool("create_work_package", {
            "project_id": project_id,
            "subject": f"{wp_config['subject']} - Parent",
            "type_id": wp_config["type_id"],
            "priority_id": wp_config["priority_id"]
        })
        
        if result["status"] == "pass":
            parent_wp_id = result["output"]["id"]
            self.created_resources["work_packages"].append(parent_wp_id)
            print(f"   ✅ Parent WP created: ID={parent_wp_id}")
        else:
            print(f"   ⚠️  WP creation warning: {result['error']}")
            parent_wp_id = None
        
        # Create child work package
        if parent_wp_id:
            result = await self.invoker.invoke_tool("create_work_package", {
                "project_id": project_id,
                "subject": f"{wp_config['subject']} - Child",
                "type_id": wp_config["type_id"],
                "priority_id": wp_config["priority_id"]
            })
            
            if result["status"] == "pass":
                child_wp_id = result["output"]["id"]
                self.created_resources["work_packages"].append(child_wp_id)
                print(f"   ✅ Child WP created: ID={child_wp_id}")
            else:
                print(f"   ⚠️  Child WP creation warning: {result['error']}")
        
        print()
        
        # Save resource IDs
        print("4. Saving created resource IDs...")
        resources_file = Path(__file__).parent / "test_resources.json"
        with open(resources_file, "w") as f:
            json.dump(self.created_resources, f, indent=2)
        print(f"   ✅ Resource IDs saved to {resources_file}")
        print()
        
        # Summary
        print("=" * 60)
        print("SETUP COMPLETE")
        print("=" * 60)
        print(f"Projects created: {len(self.created_resources['projects'])}")
        print(f"Work packages created: {len(self.created_resources['work_packages'])}")
        print()
        print("Test resources are ready for regression testing.")
        print()
        
        return True


async def main():
    """Run test data setup."""
    setup = TestDataSetup()
    success = await setup.setup_all()
    sys.exit(0 if success else 1)


if __name__ == "__main__":
    asyncio.run(main())
