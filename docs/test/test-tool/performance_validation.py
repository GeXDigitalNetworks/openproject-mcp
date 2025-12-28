#!/usr/bin/env python3
"""
Performance validation script for OpenProject MCP Server
Measures tool discovery time and execution overhead
"""

import asyncio
import time
import statistics
from pathlib import Path
import sys

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from core.client import OpenProjectClient
from core.tool_registry import ToolRegistry
from core.config import Config


async def measure_discovery_time(runs=5):
    """Measure tool discovery time over multiple runs"""
    print("=" * 70)
    print("TASK 6.1: Tool Discovery Time Measurement")
    print("=" * 70)
    print(f"\nMeasuring discovery time over {runs} runs...")
    
    times = []
    
    for i in range(runs):
        # Create fresh instances
        config = Config.from_env()
        client = OpenProjectClient(
            base_url=config.base_url,
            api_key=config.api_key,
            proxy=config.proxy,
            verify_ssl=config.verify_ssl
        )
        registry = ToolRegistry()
        
        # Measure discovery time
        start_time = time.time()
        tools = registry.discover_tools(client)
        discovery_time = (time.time() - start_time) * 1000  # Convert to ms
        
        times.append(discovery_time)
        print(f"  Run {i+1}: {discovery_time:.2f}ms - {len(tools)} tools discovered")
    
    # Calculate statistics
    avg_time = statistics.mean(times)
    min_time = min(times)
    max_time = max(times)
    median_time = statistics.median(times)
    
    print(f"\n📊 Discovery Time Statistics:")
    print(f"  • Average: {avg_time:.2f}ms")
    print(f"  • Median:  {median_time:.2f}ms")
    print(f"  • Min:     {min_time:.2f}ms")
    print(f"  • Max:     {max_time:.2f}ms")
    print(f"  • Target:  < 500ms")
    
    if avg_time < 500:
        print(f"  ✅ PASS: Average discovery time ({avg_time:.2f}ms) is below 500ms threshold")
        return True, avg_time
    else:
        print(f"  ❌ FAIL: Average discovery time ({avg_time:.2f}ms) exceeds 500ms threshold")
        return False, avg_time


async def measure_execution_overhead(iterations=10):
    """Measure tool execution overhead vs direct client calls"""
    print("\n" + "=" * 70)
    print("TASK 6.2: Tool Execution Overhead Measurement")
    print("=" * 70)
    print(f"\nMeasuring execution overhead over {iterations} iterations...")
    
    config = Config.from_env()
    client = OpenProjectClient(
        base_url=config.base_url,
        api_key=config.api_key,
        proxy=config.proxy,
        verify_ssl=config.verify_ssl
    )
    registry = ToolRegistry()
    tools = registry.discover_tools(client)
    
    # Get the list_projects tool
    list_projects_tool = tools.get("list_projects")
    if not list_projects_tool:
        print("❌ ERROR: list_projects tool not found")
        await client.close()
        return False, 0
    
    # Measure direct client call time
    direct_times = []
    print("\n  Direct Client Calls:")
    for i in range(iterations):
        start_time = time.time()
        result = await client.get_projects()
        elapsed = (time.time() - start_time) * 1000
        direct_times.append(elapsed)
        if i < 3:  # Show first 3
            print(f"    Run {i+1}: {elapsed:.2f}ms")
    
    # Measure tool execution time
    tool_times = []
    print("\n  Tool Execution Calls:")
    for i in range(iterations):
        start_time = time.time()
        result = await list_projects_tool.execute({})
        elapsed = (time.time() - start_time) * 1000
        tool_times.append(elapsed)
        if i < 3:  # Show first 3
            print(f"    Run {i+1}: {elapsed:.2f}ms")
    
    # Calculate statistics
    avg_direct = statistics.mean(direct_times)
    avg_tool = statistics.mean(tool_times)
    overhead = avg_tool - avg_direct
    overhead_percent = (overhead / avg_direct) * 100
    
    print(f"\n📊 Execution Time Statistics:")
    print(f"  • Direct Client:  {avg_direct:.2f}ms (avg)")
    print(f"  • Tool Execution: {avg_tool:.2f}ms (avg)")
    print(f"  • Overhead:       {overhead:.2f}ms ({overhead_percent:.2f}%)")
    print(f"  • Target:         < 5% overhead")
    
    if overhead_percent < 5:
        print(f"  ✅ PASS: Overhead ({overhead_percent:.2f}%) is below 5% threshold")
        result = True
    else:
        print(f"  ❌ FAIL: Overhead ({overhead_percent:.2f}%) exceeds 5% threshold")
        result = False
    
    return result, overhead_percent


async def measure_memory_footprint():
    """Measure memory footprint of 48 tool objects"""
    print("\n" + "=" * 70)
    print("TASK 6.3: Memory Footprint Measurement")
    print("=" * 70)
    
    try:
        import psutil
        import os
        
        process = psutil.Process(os.getpid())
        
        # Measure memory before tool discovery
        mem_before = process.memory_info().rss / 1024 / 1024  # Convert to MB
        
        config = Config.from_env()
        client = OpenProjectClient(
            base_url=config.base_url,
            api_key=config.api_key,
            proxy=config.proxy,
            verify_ssl=config.verify_ssl
        )
        registry = ToolRegistry()
        
        # Discover tools
        tools = registry.discover_tools(client)
        
        # Measure memory after tool discovery
        mem_after = process.memory_info().rss / 1024 / 1024  # Convert to MB
        mem_increase = mem_after - mem_before
        
        print(f"\n📊 Memory Footprint:")
        print(f"  • Before discovery: {mem_before:.2f} MB")
        print(f"  • After discovery:  {mem_after:.2f} MB")
        print(f"  • Increase:         {mem_increase:.2f} MB")
        print(f"  • Per tool:         {mem_increase / len(tools):.4f} MB")
        print(f"  • Tool count:       {len(tools)} tools")
        
    except ImportError:
        print("\n⚠️  psutil not installed - skipping memory measurement")
        print("  Install with: pip install psutil")


async def main():
    """Run all performance tests"""
    print("\n" + "=" * 70)
    print("OpenProject MCP Server - Performance Validation")
    print("=" * 70)
    
    # Task 6.1: Discovery time
    discovery_pass, discovery_time = await measure_discovery_time(runs=5)
    
    # Task 6.2: Execution overhead
    overhead_pass, overhead_percent = await measure_execution_overhead(iterations=10)
    
    # Task 6.3: Memory footprint (optional)
    await measure_memory_footprint()
    
    # Summary
    print("\n" + "=" * 70)
    print("Performance Validation Summary")
    print("=" * 70)
    print(f"\n✅ Task 6.1: Tool Discovery - {'PASS' if discovery_pass else 'FAIL'}")
    print(f"   Average: {discovery_time:.2f}ms (target: <500ms)")
    print(f"\n✅ Task 6.2: Execution Overhead - {'PASS' if overhead_pass else 'FAIL'}")
    print(f"   Overhead: {overhead_percent:.2f}% (target: <5%)")
    
    if discovery_pass and overhead_pass:
        print(f"\n🎉 All performance targets met!")
        return 0
    else:
        print(f"\n⚠️  Some performance targets not met")
        return 1


if __name__ == "__main__":
    exit_code = asyncio.run(main())
    sys.exit(exit_code)
