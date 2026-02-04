# MCP Server - Advanced File System & Command Execution

A powerful Model Context Protocol (MCP) server that enables AI agents to:
- Read, write, copy, move, and delete files
- List and search directories recursively
- Execute shell commands with environment variables
- Run Python scripts with arguments
- Access Git repository information
- Analyze project structure and statistics

## Setup

1. Install dependencies:
```bash
pip install -r requirements.txt
```

2. Make executable and run:
```bash
chmod +x server.py
python server.py
```

## Available Tools

### File System Tools

**read_file**
- Read file contents with encoding support
- Params: `path` (string), `encoding` (string, optional, default: "utf-8")
- Returns: content, size, path, encoding

**write_file**
- Write or append content to file
- Params: `path` (string), `content` (string), `append` (boolean, optional)
- Returns: success status, path, size

**list_directory**
- List directory contents with optional recursion
- Params: `path` (string), `recursive` (boolean), `max_depth` (integer)
- Returns: items array with name, type, path, size

**delete_file**
- Delete file or directory
- Params: `path` (string), `force` (boolean, optional)
- Returns: success status

**copy_file**
- Copy file or directory
- Params: `source` (string), `destination` (string)
- Returns: source, destination paths

**move_file**
- Move or rename file/directory
- Params: `source` (string), `destination` (string)
- Returns: source, destination paths

**get_file_info**
- Get detailed file/directory information
- Params: `path` (string)
- Returns: size, created, modified, permissions, item_count (for dirs)

**search_files**
- Search for files matching pattern
- Params: `directory` (string), `pattern` (string), `file_type` (string: "all", "file", "dir")
- Returns: matches array with paths and types

### Command Tools

**run_command**
- Execute shell command with timeout and environment variables
- Params: `command` (string), `cwd` (string), `timeout` (integer, default: 60), `env` (object)
- Returns: stdout, stderr, returncode, success status

**run_script**
- Execute Python or shell script with arguments
- Params: `script_path` (string), `args` (array), `cwd` (string)
- Returns: stdout, stderr, returncode

### Git Tools

**git_status**
- Get repository status
- Params: `repo_path` (string, optional)
- Returns: array of changes with status and file path

**git_log**
- Get commit history
- Params: `repo_path` (string), `limit` (integer, default: 10)
- Returns: commits array with hash and message

### Project Tools

**analyze_project**
- Analyze project structure and statistics
- Params: `root_path` (string, optional)
- Returns: file count, directory count, file types breakdown, total size

## Usage Examples

```json
{"tool": "read_file", "params": {"path": "src/main.py"}}
{"tool": "write_file", "params": {"path": "output.txt", "content": "Hello"}}
{"tool": "list_directory", "params": {"path": ".", "recursive": true, "max_depth": 2}}
{"tool": "search_files", "params": {"directory": ".", "pattern": "*.py", "file_type": "file"}}
{"tool": "run_command", "params": {"command": "npm run build", "timeout": 120}}
{"tool": "run_script", "params": {"script_path": "scripts/deploy.py", "args": ["--prod"]}}
{"tool": "git_status", "params": {"repo_path": "."}}
{"tool": "git_log", "params": {"repo_path": ".", "limit": 20}}
{"tool": "analyze_project", "params": {"root_path": "."}}
```

## Integration with Kiro

Configure in `.kiro/settings/mcp.json`:

```json
{
  "mcpServers": {
    "local-fs": {
      "command": "python",
      "args": ["/full/path/to/mcp-server/server.py"],
      "disabled": false,
      "autoApprove": [
        "read_file",
        "list_directory",
        "search_files",
        "get_file_info",
        "run_command",
        "git_status",
        "git_log",
        "analyze_project"
      ]
    }
  }
}
```

## Security Considerations

- Commands run with current user permissions
- 60-second default timeout on commands (configurable)
- No built-in path restrictions - consider adding if needed
- Git operations require git to be installed
- Environment variables can be passed to commands
- All paths are resolved to absolute paths for safety

## Advanced Features

- **Recursive directory listing** with configurable depth
- **Pattern-based file search** using glob patterns
- **File metadata** including timestamps and permissions
- **Git integration** for repository operations
- **Project analysis** for statistics and structure
- **Custom environment variables** for command execution
- **Script execution** with argument passing
