# OpenProject MCP Test Automation Tools

Automated testing tools for the OpenProject MCP Server regression test suite.

## Tools

### 1. `test_runner.py`
Main test automation script that executes all 48 MCP tools and generates test results.

### 2. `setup_test_data.py`
Creates test resources needed for testing (project, work packages, memberships, etc.).

### 3. `cleanup_test_data.py`
Removes test data created during testing.

### 4. `result_formatter.py`
Formats test results into the markdown template format.

### 5. `mcp_invoker.py`
Core utility to invoke MCP tools programmatically.

## Usage

```bash
# 1. Set up test data
python test/test-tool/setup_test_data.py

# 2. Run all tests
python test/test-tool/test_runner.py

# 3. Clean up test data
python test/test-tool/cleanup_test_data.py
```

## Configuration

Edit `test_config.json` to customize test parameters and environment settings.
