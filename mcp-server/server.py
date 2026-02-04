#!/usr/bin/env python3
"""
MCP Server for file system and command execution
Implements the official Model Context Protocol (JSON-RPC 2.0)
"""

import json
import sys
from typing import Any
from tools import FileSystemTools, CommandTools, GitTools, ProjectTools

JSONRPC_VERSION = "2.0"
MCP_VERSION = "2024-11-05"

class MCPServer:
    def __init__(self):
        self.fs_tools = FileSystemTools()
        self.cmd_tools = CommandTools()
        self.git_tools = GitTools()
        self.project_tools = ProjectTools()
        
        self.tools_registry = {
            "read_file": {
                "description": "Read file contents with encoding support",
                "inputSchema": {
                    "type": "object",
                    "properties": {
                        "path": {"type": "string", "description": "Path to file"},
                        "encoding": {"type": "string", "default": "utf-8"}
                    },
                    "required": ["path"]
                },
                "handler": self.handle_read_file
            },
            "write_file": {
                "description": "Write or append content to file",
                "inputSchema": {
                    "type": "object",
                    "properties": {
                        "path": {"type": "string"},
                        "content": {"type": "string"},
                        "append": {"type": "boolean", "default": False}
                    },
                    "required": ["path", "content"]
                },
                "handler": self.handle_write_file
            },
            "list_directory": {
                "description": "List directory contents with optional recursion",
                "inputSchema": {
                    "type": "object",
                    "properties": {
                        "path": {"type": "string", "default": "."},
                        "recursive": {"type": "boolean", "default": False},
                        "max_depth": {"type": "integer", "default": 3}
                    }
                },
                "handler": self.handle_list_directory
            },
            "delete_file": {
                "description": "Delete file or directory",
                "inputSchema": {
                    "type": "object",
                    "properties": {
                        "path": {"type": "string"},
                        "force": {"type": "boolean", "default": False}
                    },
                    "required": ["path"]
                },
                "handler": self.handle_delete_file
            },
            "copy_file": {
                "description": "Copy file or directory",
                "inputSchema": {
                    "type": "object",
                    "properties": {
                        "source": {"type": "string"},
                        "destination": {"type": "string"}
                    },
                    "required": ["source", "destination"]
                },
                "handler": self.handle_copy_file
            },
            "move_file": {
                "description": "Move or rename file/directory",
                "inputSchema": {
                    "type": "object",
                    "properties": {
                        "source": {"type": "string"},
                        "destination": {"type": "string"}
                    },
                    "required": ["source", "destination"]
                },
                "handler": self.handle_move_file
            },
            "get_file_info": {
                "description": "Get detailed file/directory information",
                "inputSchema": {
                    "type": "object",
                    "properties": {
                        "path": {"type": "string"}
                    },
                    "required": ["path"]
                },
                "handler": self.handle_get_file_info
            },
            "search_files": {
                "description": "Search for files matching pattern",
                "inputSchema": {
                    "type": "object",
                    "properties": {
                        "directory": {"type": "string", "default": "."},
                        "pattern": {"type": "string"},
                        "file_type": {"type": "string", "enum": ["all", "file", "dir"], "default": "all"}
                    },
                    "required": ["pattern"]
                },
                "handler": self.handle_search_files
            },
            "run_command": {
                "description": "Execute shell command with timeout",
                "inputSchema": {
                    "type": "object",
                    "properties": {
                        "command": {"type": "string"},
                        "cwd": {"type": "string"},
                        "timeout": {"type": "integer", "default": 60}
                    },
                    "required": ["command"]
                },
                "handler": self.handle_run_command
            },
            "run_script": {
                "description": "Execute Python or shell script",
                "inputSchema": {
                    "type": "object",
                    "properties": {
                        "script_path": {"type": "string"},
                        "args": {"type": "array", "items": {"type": "string"}},
                        "cwd": {"type": "string"}
                    },
                    "required": ["script_path"]
                },
                "handler": self.handle_run_script
            },
            "git_status": {
                "description": "Get git repository status",
                "inputSchema": {
                    "type": "object",
                    "properties": {
                        "repo_path": {"type": "string", "default": "."}
                    }
                },
                "handler": self.handle_git_status
            },
            "git_log": {
                "description": "Get git commit history",
                "inputSchema": {
                    "type": "object",
                    "properties": {
                        "repo_path": {"type": "string", "default": "."},
                        "limit": {"type": "integer", "default": 10}
                    }
                },
                "handler": self.handle_git_log
            },
            "analyze_project": {
                "description": "Analyze project structure and statistics",
                "inputSchema": {
                    "type": "object",
                    "properties": {
                        "root_path": {"type": "string", "default": "."}
                    }
                },
                "handler": self.handle_analyze_project
            }
        }
    
    # Tool Handlers
    def handle_read_file(self, params: dict) -> dict[str, Any]:
        path = params.get("path")
        encoding = params.get("encoding", "utf-8")
        if not path:
            return {"error": "path parameter required"}
        return self.fs_tools.read_file(path, encoding)
    
    def handle_write_file(self, params: dict) -> dict[str, Any]:
        path = params.get("path")
        content = params.get("content")
        append = params.get("append", False)
        if not path or content is None:
            return {"error": "path and content parameters required"}
        return self.fs_tools.write_file(path, content, append)
    
    def handle_list_directory(self, params: dict) -> dict[str, Any]:
        path = params.get("path", ".")
        recursive = params.get("recursive", False)
        max_depth = params.get("max_depth", 3)
        return self.fs_tools.list_directory(path, recursive, max_depth)
    
    def handle_delete_file(self, params: dict) -> dict[str, Any]:
        path = params.get("path")
        force = params.get("force", False)
        if not path:
            return {"error": "path parameter required"}
        return self.fs_tools.delete_file(path, force)
    
    def handle_copy_file(self, params: dict) -> dict[str, Any]:
        source = params.get("source")
        destination = params.get("destination")
        if not source or not destination:
            return {"error": "source and destination parameters required"}
        return self.fs_tools.copy_file(source, destination)
    
    def handle_move_file(self, params: dict) -> dict[str, Any]:
        source = params.get("source")
        destination = params.get("destination")
        if not source or not destination:
            return {"error": "source and destination parameters required"}
        return self.fs_tools.move_file(source, destination)
    
    def handle_get_file_info(self, params: dict) -> dict[str, Any]:
        path = params.get("path")
        if not path:
            return {"error": "path parameter required"}
        return self.fs_tools.get_file_info(path)
    
    def handle_search_files(self, params: dict) -> dict[str, Any]:
        directory = params.get("directory", ".")
        pattern = params.get("pattern", "*")
        file_type = params.get("file_type", "all")
        return self.fs_tools.search_files(directory, pattern, file_type)
    
    def handle_run_command(self, params: dict) -> dict[str, Any]:
        command = params.get("command")
        cwd = params.get("cwd")
        timeout = params.get("timeout", 60)
        env = params.get("env")
        if not command:
            return {"error": "command parameter required"}
        return self.cmd_tools.run_command(command, cwd, timeout, env)
    
    def handle_run_script(self, params: dict) -> dict[str, Any]:
        script_path = params.get("script_path")
        args = params.get("args", [])
        cwd = params.get("cwd")
        if not script_path:
            return {"error": "script_path parameter required"}
        return self.cmd_tools.run_script(script_path, args, cwd)
    
    def handle_git_status(self, params: dict) -> dict[str, Any]:
        repo_path = params.get("repo_path", ".")
        return self.git_tools.git_status(repo_path)
    
    def handle_git_log(self, params: dict) -> dict[str, Any]:
        repo_path = params.get("repo_path", ".")
        limit = params.get("limit", 10)
        return self.git_tools.git_log(repo_path, limit)
    
    def handle_analyze_project(self, params: dict) -> dict[str, Any]:
        root_path = params.get("root_path", ".")
        return self.project_tools.analyze_project(root_path)
    
    # MCP Protocol Methods
    def handle_initialize(self, params: dict) -> dict:
        return {
            "protocolVersion": MCP_VERSION,
            "capabilities": {
                "tools": {}
            },
            "serverInfo": {
                "name": "local-fs",
                "version": "1.0.0"
            }
        }
    
    def handle_tools_list(self, params: dict) -> dict:
        tools = []
        for name, info in self.tools_registry.items():
            tools.append({
                "name": name,
                "description": info["description"],
                "inputSchema": info["inputSchema"]
            })
        return {"tools": tools}
    
    def handle_tools_call(self, params: dict) -> dict:
        tool_name = params.get("name")
        arguments = params.get("arguments", {})
        
        if tool_name not in self.tools_registry:
            return {"content": [{"type": "text", "text": f"Unknown tool: {tool_name}"}], "isError": True}
        
        handler = self.tools_registry[tool_name]["handler"]
        result = handler(arguments)
        
        if "error" in result:
            return {"content": [{"type": "text", "text": result["error"]}], "isError": True}
        
        return {"content": [{"type": "text", "text": json.dumps(result, indent=2)}]}
    
    def process_request(self, request: dict) -> dict:
        method = request.get("method", "")
        params = request.get("params", {})
        req_id = request.get("id")
        
        handlers = {
            "initialize": self.handle_initialize,
            "notifications/initialized": lambda p: None,
            "tools/list": self.handle_tools_list,
            "tools/call": self.handle_tools_call,
        }
        
        if method in handlers:
            handler = handlers[method]
            result = handler(params)
            if result is None:  # Notification, no response needed
                return None
            return {"jsonrpc": JSONRPC_VERSION, "id": req_id, "result": result}
        
        return {
            "jsonrpc": JSONRPC_VERSION,
            "id": req_id,
            "error": {"code": -32601, "message": f"Method not found: {method}"}
        }
    
    def run(self):
        print("MCP Server started. Waiting for requests...", file=sys.stderr)
        
        try:
            for line in sys.stdin:
                line = line.strip()
                if not line:
                    continue
                
                try:
                    request = json.loads(line)
                    response = self.process_request(request)
                    if response:
                        print(json.dumps(response), flush=True)
                except json.JSONDecodeError as e:
                    error_response = {
                        "jsonrpc": JSONRPC_VERSION,
                        "id": None,
                        "error": {"code": -32700, "message": f"Parse error: {str(e)}"}
                    }
                    print(json.dumps(error_response), flush=True)
        except KeyboardInterrupt:
            print("Server stopped", file=sys.stderr)


if __name__ == "__main__":
    server = MCPServer()
    server.run()
