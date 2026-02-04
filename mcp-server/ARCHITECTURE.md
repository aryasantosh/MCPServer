# MCP Server Architecture

## Overview

This MCP server provides a comprehensive interface for AI agents to interact with the file system, execute commands, and analyze projects. It's built with modularity and extensibility in mind.

## Architecture Diagram

```
┌─────────────────────────────────────────────────────────────┐
│                    Kiro IDE / AI Agent                      │
└────────────────────────┬────────────────────────────────────┘
                         │ JSON Requests
                         ▼
┌─────────────────────────────────────────────────────────────┐
│                    MCPServer (Main)                         │
│  - Request routing                                          │
│  - Tool dispatch                                            │
│  - Response formatting                                      │
└────────────────────────┬────────────────────────────────────┘
                         │
        ┌────────────────┼────────────────┬──────────────┐
        ▼                ▼                ▼              ▼
┌──────────────┐ ┌──────────────┐ ┌──────────────┐ ┌──────────────┐
│ FileSystem   │ │   Command    │ │     Git      │ │   Project    │
│   Tools      │ │    Tools     │ │    Tools     │ │    Tools     │
├──────────────┤ ├──────────────┤ ├──────────────┤ ├──────────────┤
│ read_file    │ │run_command   │ │git_status    │ │analyze_      │
│ write_file   │ │run_script    │ │git_log       │ │project       │
│ list_dir     │ │              │ │              │ │              │
│ delete_file  │ │              │ │              │ │              │
│ copy_file    │ │              │ │              │ │              │
│ move_file    │ │              │ │              │ │              │
│ get_info     │ │              │ │              │ │              │
│ search_files │ │              │ │              │ │              │
└──────────────┘ └──────────────┘ └──────────────┘ └──────────────┘
        │                │                │              │
        └────────────────┼────────────────┴──────────────┘
                         │
                         ▼
        ┌────────────────────────────────┐
        │   Operating System / Shell     │
        │   - File System                │
        │   - Process Execution          │
        │   - Git Repository             │
        └────────────────────────────────┘
```

## Component Details

### MCPServer (server.py)
**Responsibility:** Main orchestrator and request handler

**Key Methods:**
- `__init__()` - Initialize all tool modules
- `process_request()` - Route incoming requests to handlers
- `run()` - Main event loop reading from stdin

**Flow:**
1. Receives JSON request from stdin
2. Extracts tool name and parameters
3. Routes to appropriate handler
4. Returns JSON response to stdout

### FileSystemTools (tools.py)
**Responsibility:** All file and directory operations

**Tools:**
- `read_file()` - Read with encoding support
- `write_file()` - Write/append with directory creation
- `list_directory()` - Recursive listing with depth control
- `delete_file()` - Delete files/directories
- `copy_file()` - Copy with directory support
- `move_file()` - Move/rename operations
- `get_file_info()` - Metadata retrieval
- `search_files()` - Pattern-based search

**Safety Features:**
- Path resolution to absolute paths
- Permission error handling
- Existence checks before operations

### CommandTools (tools.py)
**Responsibility:** Command execution and script running

**Tools:**
- `run_command()` - Execute shell commands with timeout
- `run_script()` - Run Python/shell scripts with args

**Features:**
- Configurable timeout (default 60s)
- Environment variable support
- Stdout/stderr capture
- Return code tracking

### GitTools (tools.py)
**Responsibility:** Git repository operations

**Tools:**
- `git_status()` - Get repository status
- `git_log()` - Retrieve commit history

**Features:**
- Configurable commit limit
- Parsed output format
- Error handling for non-git directories

### ProjectTools (tools.py)
**Responsibility:** Project analysis and statistics

**Tools:**
- `analyze_project()` - Gather project statistics

**Metrics:**
- Total files and directories
- File type breakdown
- Total size calculation

## Data Flow

### Request Format
```json
{
  "tool": "tool_name",
  "params": {
    "param1": "value1",
    "param2": "value2"
  }
}
```

### Response Format
```json
{
  "success": true,
  "data": {...},
  "error": null
}
```

Or on error:
```json
{
  "error": "Error message",
  "success": false
}
```

## Tool Categories

### Category 1: File Operations
- **Purpose:** Manage files and directories
- **Timeout:** 10-30 seconds
- **Use Cases:** Reading configs, writing logs, organizing files

### Category 2: Command Execution
- **Purpose:** Run arbitrary commands
- **Timeout:** 60-300 seconds (configurable)
- **Use Cases:** Build, test, deploy, scripts

### Category 3: Git Operations
- **Purpose:** Repository management
- **Timeout:** 10 seconds
- **Use Cases:** Status checks, history review, automation

### Category 4: Project Analysis
- **Purpose:** Understand project structure
- **Timeout:** 30 seconds
- **Use Cases:** Statistics, reporting, planning

## Error Handling Strategy

### Level 1: Input Validation
```python
if not path:
    return {"error": "path parameter required"}
```

### Level 2: Operation Execution
```python
try:
    # operation
except Exception as e:
    return {"error": str(e)}
```

### Level 3: Graceful Degradation
```python
try:
    for item in directory.iterdir():
        # process
except PermissionError:
    pass  # Skip and continue
```

## Performance Considerations

### Optimization Techniques

1. **Lazy Loading**
   - Only load what's needed
   - Configurable recursion depth

2. **Caching Opportunities**
   - Project analysis results
   - Git status (with TTL)

3. **Batch Operations**
   - Process multiple files efficiently
   - Parallel execution where possible

4. **Resource Limits**
   - Timeout on long operations
   - Memory-efficient streaming

### Scalability

- **Small Projects:** All tools work instantly
- **Medium Projects:** Use max_depth and patterns
- **Large Projects:** Implement caching layer

## Security Architecture

### Input Sanitization
- Path resolution to absolute paths
- No shell injection via parameters
- Type validation on all inputs

### Output Sanitization
- JSON encoding prevents injection
- Error messages don't leak sensitive info
- Command output captured safely

### Access Control
- File permissions respected
- User-level execution
- No privilege escalation

### Audit Trail
- All operations can be logged
- Command execution tracked
- File modifications recorded

## Extension Points

### Adding New Tools

1. **Create tool class** in tools.py
```python
class NewTools:
    @staticmethod
    def new_tool(param: str) -> dict[str, Any]:
        # implementation
        return {"success": True, "data": result}
```

2. **Add handler** in server.py
```python
def handle_new_tool(self, params: dict) -> dict[str, Any]:
    return self.new_tools.new_tool(params.get("param"))
```

3. **Register tool** in __init__
```python
self.tools["new_tool"] = self.handle_new_tool
```

### Adding New Features

- **Logging:** Add logging module
- **Caching:** Add cache layer
- **Authentication:** Add auth middleware
- **Rate Limiting:** Add rate limiter
- **Metrics:** Add monitoring

## Testing Strategy

### Unit Tests
- Individual tool functions
- Error conditions
- Edge cases

### Integration Tests
- Tool interactions
- Request/response flow
- Error handling

### End-to-End Tests
- Full workflows
- Real file operations
- Command execution

### Performance Tests
- Large directory listings
- Long-running commands
- Memory usage

## Deployment Considerations

### Requirements
- Python 3.8+
- Git (for git tools)
- Shell access (for commands)

### Configuration
- Timeout settings
- Path restrictions
- Command allowlist/blocklist

### Monitoring
- Error rates
- Command execution times
- Resource usage

### Maintenance
- Log rotation
- Temporary file cleanup
- Cache invalidation

## Future Enhancements

1. **Database Tools**
   - SQL execution
   - Query results parsing

2. **Docker Integration**
   - Container management
   - Image operations

3. **Cloud Storage**
   - S3/GCS integration
   - File sync

4. **Advanced Git**
   - Diff analysis
   - Merge conflict resolution

5. **Code Analysis**
   - AST parsing
   - Complexity metrics
   - Dependency analysis

6. **Performance Profiling**
   - Memory analysis
   - CPU profiling
   - Bottleneck detection
