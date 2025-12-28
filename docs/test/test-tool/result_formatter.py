#!/usr/bin/env python3
"""
Result Formatter - Formats test results into markdown report.

Converts test execution results into the regression test markdown format.
"""

import json
from datetime import datetime
from pathlib import Path
from typing import List, Dict


class ResultFormatter:
    """Format test results into markdown."""
    
    def __init__(self, template_path: str, output_path: str):
        """
        Initialize formatter.
        
        Args:
            template_path: Path to test template markdown
            output_path: Path to output results markdown
        """
        self.template_path = Path(template_path)
        self.output_path = Path(output_path)
    
    def format_results(self, results: List[Dict], metadata: Dict):
        """
        Format test results into markdown report.
        
        Args:
            results: List of test result dictionaries
            metadata: Test execution metadata (tester, date, etc.)
        """
        # Read template
        with open(self.template_path) as f:
            content = f.read()
        
        # Replace metadata
        content = content.replace("**Tester Name:** _____________", 
                                 f"**Tester Name:** {metadata.get('tester', 'Automated')}")
        content = content.replace("**Date:** _____________", 
                                 f"**Date:** {metadata.get('date', datetime.now().strftime('%Y-%m-%d'))}")
        content = content.replace("**Environment:** _____________", 
                                 f"**Environment:** {metadata.get('environment', 'Test')}")
        
        # Calculate summary
        total = len(results)
        passed = sum(1 for r in results if r["status"] == "pass")
        failed = sum(1 for r in results if r["status"] == "fail")
        skipped = sum(1 for r in results if r["status"] == "skip")
        success_rate = (passed / total * 100) if total > 0 else 0
        
        # Update summary
        content = content.replace("**Total Tests Run:** _______", 
                                 f"**Total Tests Run:** {total}")
        content = content.replace("**Passed:** _______", 
                                 f"**Passed:** {passed}")
        content = content.replace("**Failed:** _______", 
                                 f"**Failed:** {failed}")
        content = content.replace("**Skipped:** _______", 
                                 f"**Skipped:** {skipped}")
        content = content.replace("**Success Rate:** _______%", 
                                 f"**Success Rate:** {success_rate:.1f}%")
        
        # Update individual test results
        for result in results:
            tool_name = result["tool"]
            status = result["status"].upper()
            
            # Find and replace [ PASS / FAIL ] markers
            # This is simplified - would need more sophisticated parsing
            # to match specific tools to their result fields
        
        # Write output
        self.output_path.parent.mkdir(parents=True, exist_ok=True)
        with open(self.output_path, "w") as f:
            f.write(content)
        
        print(f"✅ Results written to: {self.output_path}")
        print(f"   Total: {total}, Passed: {passed}, Failed: {failed}, Skipped: {skipped}")
        print(f"   Success Rate: {success_rate:.1f}%")
    
    def format_summary_table(self, results: List[Dict]) -> str:
        """Generate summary table from results."""
        # Group by category
        categories = {}
        for result in results:
            category = result.get("category", "Unknown")
            if category not in categories:
                categories[category] = {"total": 0, "passed": 0, "failed": 0}
            
            categories[category]["total"] += 1
            if result["status"] == "pass":
                categories[category]["passed"] += 1
            elif result["status"] == "fail":
                categories[category]["failed"] += 1
        
        # Build table
        lines = [
            "| Category | Total | Tested | Passed | Failed | Notes |",
            "|----------|-------|--------|--------|--------|-------|"
        ]
        
        for category, stats in sorted(categories.items()):
            lines.append(
                f"| {category} | {stats['total']} | {stats['total']} | "
                f"{stats['passed']} | {stats['failed']} | |"
            )
        
        return "\n".join(lines)


def main():
    """Test the formatter."""
    formatter = ResultFormatter(
        template_path="test/regression/test-regression.md",
        output_path="test/results/test-regression-test.md"
    )
    
    # Sample results
    results = [
        {"tool": "manage_mcp", "status": "pass", "category": "Utilities"},
        {"tool": "list_projects", "status": "pass", "category": "Projects"},
        {"tool": "get_project", "status": "fail", "category": "Projects"},
    ]
    
    metadata = {
        "tester": "Test User",
        "date": "2025-12-25",
        "environment": "Test Environment"
    }
    
    formatter.format_results(results, metadata)


if __name__ == "__main__":
    main()
