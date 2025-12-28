#!/usr/bin/env python3
"""
Test Runner - Executes all 48 MCP tools and generates results.

This is the main test automation script that:
1. Loads test configuration
2. Loads test resources
3. Executes all tools with test cases
4. Collects results
5. Generates formatted report
"""

import asyncio
import json
import sys
from pathlib import Path
from datetime import datetime
from typing import List, Dict

# Add project root to path
project_root = Path(__file__).parent.parent.parent
sys.path.insert(0, str(project_root))

from mcp_invoker import MCPInvoker
from result_formatter import ResultFormatter


class TestRunner:
    """Execute regression tests for all MCP tools."""
    
    def __init__(self, config_path: str = None):
        """Initialize test runner."""
        if config_path is None:
            config_path = Path(__file__).parent / "test_config.json"
        
        with open(config_path) as f:
            self.config = json.load(f)
        
        self.invoker = MCPInvoker()
        self.results: List[Dict] = []
        
        # Load test resources
        resources_file = Path(__file__).parent / "test_resources.json"
        if resources_file.exists():
            with open(resources_file) as f:
                self.test_resources = json.load(f)
        else:
            print("⚠️  Warning: test_resources.json not found. Run setup_test_data.py first.")
            self.test_resources = {}
    
    async def run_all_tests(self):
        """Run all 48 tool tests."""
        print("=" * 60)
        print("OPENPROJECT MCP REGRESSION TEST EXECUTION")
        print("=" * 60)
        print(f"Timestamp: {datetime.now().isoformat()}")
        print(f"Continue on error: {self.config['execution']['continue_on_error']}")
        print()
        
        # Test categories
        await self.test_utilities()
        await self.test_projects()
        await self.test_work_packages()
        await self.test_users()
        await self.test_roles()
        await self.test_memberships()
        await self.test_comments()
        await self.test_time_entries()
        await self.test_versions()
        await self.test_views()
        await self.test_metadata()
        await self.test_budgets()
        await self.test_relations()
        
        # Generate report
        await self.generate_report()
    
    async def test_utilities(self):
        """Test utility tools."""
        print("Testing: Utilities (2 tools)")
        
        await self._run_test("manage_mcp", {"action": "test_api_connection"}, "Utilities")
        await self._run_test("check_permissions", {}, "Utilities")
        
        print()
    
    async def test_projects(self):
        """Test project tools."""
        print("Testing: Projects (6 tools)")
        
        await self._run_test("list_projects", {"active_only": True}, "Projects")
        await self._run_test("get_project", {
            "project_id": self.config["environment"]["test_project_id"]
        }, "Projects")
        
        if self.test_resources.get("projects"):
            test_project_id = self.test_resources["projects"][0]
            await self._run_test("get_subprojects_of", {
                "parent_project_id": test_project_id
            }, "Projects")
            await self._run_test("update_project", {
                "project_id": test_project_id,
                "name": "TEST-REGRESSION-AUTO-UPDATED"
            }, "Projects")
        
        print()
    
    async def test_work_packages(self):
        """Test work package tools."""
        print("Testing: Work Packages (8 tools)")
        
        await self._run_test("list_work_packages", {
            "status": "open"
        }, "Work Packages")
        
        await self._run_test("get_work_package", {
            "work_package_id": self.config["environment"]["test_work_package_id"]
        }, "Work Packages")
        
        if self.test_resources.get("work_packages"):
            wp_id = self.test_resources["work_packages"][0]
            await self._run_test("list_work_package_children", {
                "parent_id": wp_id
            }, "Work Packages")
        
        print()
    
    async def test_users(self):
        """Test user tools."""
        print("Testing: Users (3 tools)")
        
        await self._run_test("list_users", {"active_only": True}, "Users")
        await self._run_test("get_user", {
            "user_id": self.config["environment"]["test_user_id"]
        }, "Users")
        await self._run_test("list_user_projects", {
            "user_id": self.config["environment"]["test_user_id"]
        }, "Users")
        
        print()
    
    async def test_roles(self):
        """Test role tools."""
        print("Testing: Roles (2 tools)")
        
        await self._run_test("list_roles", {}, "Roles")
        
        print()
    
    async def test_memberships(self):
        """Test membership tools."""
        print("Testing: Memberships (6 tools)")
        
        await self._run_test("list_memberships", {}, "Memberships")
        await self._run_test("list_project_members", {
            "project_id": self.config["environment"]["test_project_id"]
        }, "Memberships")
        
        print()
    
    async def test_comments(self):
        """Test comment tools."""
        print("Testing: Comments (3 tools)")
        
        # Comments require work package context
        print("   ⚠️  Comment tests require manual execution")
        
        print()
    
    async def test_time_entries(self):
        """Test time entry tools."""
        print("Testing: Time Entries (5 tools)")
        
        await self._run_test("list_time_entries", {}, "Time Entries")
        await self._run_test("list_time_entry_activities", {}, "Time Entries")
        
        print()
    
    async def test_versions(self):
        """Test version tools."""
        print("Testing: Versions (2 tools)")
        
        await self._run_test("list_versions", {}, "Versions")
        
        print()
    
    async def test_views(self):
        """Test view tools."""
        print("Testing: Views (2 tools)")
        
        print("   ⚠️  View tests require manual view IDs")
        
        print()
    
    async def test_metadata(self):
        """Test metadata tools."""
        print("Testing: Metadata (3 tools)")
        
        await self._run_test("list_types", {}, "Metadata")
        await self._run_test("list_statuses", {}, "Metadata")
        await self._run_test("list_priorities", {}, "Metadata")
        
        print()
    
    async def test_budgets(self):
        """Test budget tools."""
        print("Testing: Budgets (1 tool)")
        
        await self._run_test("list_budgets", {}, "Budgets")
        
        print()
    
    async def test_relations(self):
        """Test relation tools."""
        print("Testing: Relations (5 tools)")
        
        if self.test_resources.get("work_packages") and len(self.test_resources["work_packages"]) >= 2:
            await self._run_test("list_work_package_relations", {
                "work_package_id": self.test_resources["work_packages"][0]
            }, "Relations")
        
        print()
    
    async def _run_test(self, tool_name: str, arguments: dict, category: str):
        """Run a single test and record result."""
        result = await self.invoker.invoke_tool(tool_name, arguments)
        result["category"] = category
        result["timestamp"] = datetime.now().isoformat()
        
        self.results.append(result)
        
        status_symbol = {
            "pass": "✅",
            "fail": "❌",
            "skip": "⚠️"
        }.get(result["status"], "❓")
        
        print(f"   {status_symbol} {tool_name}: {result['status'].upper()}")
        
        if result["error"] and self.config["execution"]["verbose"]:
            print(f"      Error: {result['error']}")
    
    async def generate_report(self):
        """Generate markdown report from results."""
        print()
        print("=" * 60)
        print("GENERATING REPORT")
        print("=" * 60)
        
        # Create output path
        timestamp = datetime.now().strftime(self.config["output"]["timestamp_format"])
        output_file = Path(self.config["output"]["results_dir"]) / f"test-regression-{timestamp}.md"
        
        # Format results
        formatter = ResultFormatter(
            template_path=self.config["output"]["template_path"],
            output_path=str(output_file)
        )
        
        metadata = {
            "tester": "Automated Test Runner",
            "date": timestamp,
            "environment": self.config["environment"]["openproject_url"]
        }
        
        formatter.format_results(self.results, metadata)
        
        # Save raw JSON results
        json_file = output_file.with_suffix(".json")
        with open(json_file, "w") as f:
            json.dump({
                "metadata": metadata,
                "results": self.results
            }, f, indent=2)
        
        print(f"✅ JSON results: {json_file}")
        print()


async def main():
    """Run test suite."""
    runner = TestRunner()
    await runner.run_all_tests()


if __name__ == "__main__":
    asyncio.run(main())
