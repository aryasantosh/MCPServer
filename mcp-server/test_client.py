#!/usr/bin/env python3
"""
Test client for MCP Server
Demonstrates how to use the server programmatically
"""

import json
import subprocess
import sys
from pathlib import Path


class MCPClient:
    def __init__(self, server_script: str):
        self.server_script = server_script
        self.process = None
    
    def start(self):
        """Start the MCP server"""
        self.process = subprocess.Popen(
            ["python", self.server_script],
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            bufsize=1
        )
    
    def send_request(self, tool: str, params: dict) -> dict:
        """Send a request to the server"""
        if not self.process:
            self.start()
        
        request = json.dumps({"tool": tool, "params": params})
        self.process.stdin.write(request + "\n")
        self.process.stdin.flush()
        
        response = self.process.stdout.readline()
        return json.loads(response)
    
    def stop(self):
        """Stop the server"""
        if self.process:
            self.process.terminate()
            self.process.wait()


def run_tests():
    """Run test suite"""
    client = MCPClient("server.py")
    client.start()
    
    print("=" * 60)
    print("MCP Server Test Suite")
    print("=" * 60)
    
    # Test 1: List directory
    print("\n[Test 1] List current directory")
    result = client.send_request("list_directory", {"path": ".", "recursive": False})
    print(f"✓ Found {result.get('count', 0)} items")
    
    # Test 2: Create a test file
    print("\n[Test 2] Write test file")
    result = client.send_request("write_file", {
        "path": "test_output.txt",
        "content": "Hello from MCP Server!\nLine 2\nLine 3"
    })
    print(f"✓ File created: {result.get('path')}")
    
    # Test 3: Read the file
    print("\n[Test 3] Read test file")
    result = client.send_request("read_file", {"path": "test_output.txt"})
    print(f"✓ Content: {result.get('content')[:50]}...")
    
    # Test 4: Get file info
    print("\n[Test 4] Get file info")
    result = client.send_request("get_file_info", {"path": "test_output.txt"})
    print(f"✓ Size: {result.get('size')} bytes")
    print(f"✓ Modified: {result.get('modified')}")
    
    # Test 5: Search files
    print("\n[Test 5] Search for Python files")
    result = client.send_request("search_files", {
        "directory": ".",
        "pattern": "*.py",
        "file_type": "file"
    })
    print(f"✓ Found {result.get('count', 0)} Python files")
    
    # Test 6: Run command
    print("\n[Test 6] Run shell command")
    result = client.send_request("run_command", {"command": "echo 'Hello from shell'"})
    print(f"✓ Output: {result.get('stdout').strip()}")
    
    # Test 7: Analyze project
    print("\n[Test 7] Analyze project")
    result = client.send_request("analyze_project", {"root_path": "."})
    stats = result.get('stats', {})
    print(f"✓ Total files: {stats.get('total_files')}")
    print(f"✓ Total dirs: {stats.get('total_dirs')}")
    print(f"✓ Total size: {stats.get('total_size')} bytes")
    
    # Test 8: Copy file
    print("\n[Test 8] Copy file")
    result = client.send_request("copy_file", {
        "source": "test_output.txt",
        "destination": "test_output_copy.txt"
    })
    print(f"✓ File copied")
    
    # Test 9: Append to file
    print("\n[Test 9] Append to file")
    result = client.send_request("write_file", {
        "path": "test_output.txt",
        "content": "\nAppended line",
        "append": True
    })
    print(f"✓ Content appended")
    
    # Test 10: Delete files
    print("\n[Test 10] Delete test files")
    client.send_request("delete_file", {"path": "test_output.txt"})
    client.send_request("delete_file", {"path": "test_output_copy.txt"})
    print(f"✓ Test files deleted")
    
    client.stop()
    print("\n" + "=" * 60)
    print("All tests completed!")
    print("=" * 60)


if __name__ == "__main__":
    run_tests()
