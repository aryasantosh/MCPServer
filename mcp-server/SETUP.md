# MCP Server Setup Guide

## Quick Start

### 1. Install Dependencies
```bash
cd mcp-server
pip install -r requirements.txt
```

### 2. Test the Server
```bash
python test_client.py
```

This will run a comprehensive test suite covering all tools.

### 3. Configure in Kiro

Edit or create `.kiro/settings/mcp.json` in your workspace:

```json
{
  "mcpServers": {
    "local-fs": {
      "command": "python",
      "args": ["/absolute/path/to/mcp-server/server.py"],
      "disabled": false,
      "autoApprove": [
        "read_file",
        "write_file",
        "list_directory",
        "get_file_info",
        "search_files",
        "run_command",
        "git_status",
        "git_log",
        "analyze_project"
      ]
    }
  }
}
```

**Important:** Use the absolute path to the server script.

### 4. Restart Kiro

After updating the config, restart Kiro or reconnect the MCP server from the MCP Server panel.

## Usage in Kiro

Once configured, you can use the tools in your agent prompts:

```
Use the run_command tool to execute: npm run build
Then use read_file to check the output in dist/index.js
```

## Tool Categories

### File Operations
- `read_file` - Read file contents
- `write_file` - Create or modify files
- `list_directory` - Browse folders
- `search_files` - Find files by pattern
- `copy_file` - Duplicate files/folders
- `move_file` - Rename or move files
- `delete_file` - Remove files/folders
- `get_file_info` - Get file metadata

### Command Execution
- `run_command` - Execute shell commands
- `run_script` - Run Python scripts with arguments

### Git Operations
- `git_status` - Check repository status
- `git_log` - View commit history

### Project Analysis
- `analyze_project` - Get project statistics

## Advanced Configuration

### Custom Timeouts
Modify command timeout in your request:
```json
{"tool": "run_command", "params": {"command": "long-running-task", "timeout": 300}}
```

### Environment Variables
Pass environment variables to commands:
```json
{
  "tool": "run_command",
  "params": {
    "command": "npm run build",
    "env": {"NODE_ENV": "production"}
  }
}
```

### Recursive Directory Listing
```json
{
  "tool": "list_directory",
  "params": {
    "path": "src",
    "recursive": true,
    "max_depth": 3
  }
}
```

## Troubleshooting

### Server won't start
- Check Python version (3.8+)
- Verify all dependencies: `pip install -r requirements.txt`
- Check file permissions: `chmod +x server.py`

### Commands timing out
- Increase timeout parameter
- Check if command is actually running: `run_command` with `timeout: 300`

### Git commands fail
- Ensure git is installed: `git --version`
- Verify you're in a git repository

### Permission denied errors
- Check file/folder permissions
- Run with appropriate user privileges

## Performance Tips

1. Use `search_files` with specific patterns instead of listing large directories
2. Set appropriate `max_depth` for recursive operations
3. Use `git_log` with `limit` parameter to avoid large outputs
4. Consider `analyze_project` for quick statistics instead of manual traversal

## Security Best Practices

1. Review `autoApprove` list - only approve necessary tools
2. Consider enabling path restrictions in `config.json`
3. Monitor command execution for suspicious patterns
4. Use environment variables for sensitive data instead of hardcoding
5. Regularly audit git logs for unauthorized changes

## Examples

### Build a project and check output
```
1. run_command: npm run build
2. read_file: dist/index.js
3. get_file_info: dist/index.js
```

### Find and analyze TypeScript files
```
1. search_files: pattern="*.ts", directory="src"
2. read_file: for each found file
3. analyze_project: get overall stats
```

### Git workflow
```
1. git_status: check changes
2. git_log: view history
3. run_command: git add/commit
```

### Project migration
```
1. analyze_project: understand structure
2. list_directory: recursive view
3. copy_file: duplicate structure
4. write_file: update configurations
```
