# MCP Server - Quick Reference

## Installation (30 seconds)

```bash
cd mcp-server
pip install -r requirements.txt
python test_client.py  # Verify it works
```

## Configuration (1 minute)

Add to `.kiro/settings/mcp.json`:
```json
{
  "mcpServers": {
    "local-fs": {
      "command": "python",
      "args": ["/absolute/path/to/mcp-server/server.py"],
      "disabled": false,
      "autoApprove": ["read_file", "write_file", "list_directory", "run_command", "git_status", "analyze_project"]
    }
  }
}
```

## All Tools at a Glance

| Tool | Purpose | Key Params |
|------|---------|-----------|
| `read_file` | Read file | `path`, `encoding` |
| `write_file` | Create/modify file | `path`, `content`, `append` |
| `list_directory` | Browse folder | `path`, `recursive`, `max_depth` |
| `delete_file` | Remove file/dir | `path`, `force` |
| `copy_file` | Duplicate | `source`, `destination` |
| `move_file` | Rename/move | `source`, `destination` |
| `get_file_info` | File metadata | `path` |
| `search_files` | Find files | `directory`, `pattern`, `file_type` |
| `run_command` | Execute command | `command`, `cwd`, `timeout`, `env` |
| `run_script` | Run script | `script_path`, `args`, `cwd` |
| `git_status` | Repo status | `repo_path` |
| `git_log` | Commit history | `repo_path`, `limit` |
| `analyze_project` | Project stats | `root_path` |

## Common Patterns

### Read a file
```json
{"tool": "read_file", "params": {"path": "src/main.py"}}
```

### Write a file
```json
{"tool": "write_file", "params": {"path": "output.txt", "content": "Hello"}}
```

### List files recursively
```json
{"tool": "list_directory", "params": {"path": ".", "recursive": true, "max_depth": 3}}
```

### Find all Python files
```json
{"tool": "search_files", "params": {"directory": ".", "pattern": "*.py"}}
```

### Run a command
```json
{"tool": "run_command", "params": {"command": "npm run build", "timeout": 120}}
```

### Check git status
```json
{"tool": "git_status", "params": {"repo_path": "."}}
```

### Get project stats
```json
{"tool": "analyze_project", "params": {"root_path": "."}}
```

## Response Examples

### Success Response
```json
{
  "success": true,
  "content": "file contents...",
  "path": "/absolute/path",
  "size": 1024
}
```

### Error Response
```json
{
  "error": "File not found: path/to/file"
}
```

### Command Response
```json
{
  "success": true,
  "command": "npm run build",
  "stdout": "Build output...",
  "stderr": "",
  "returncode": 0
}
```

## Timeout Values

- File operations: 10 seconds
- Copy/move: 30 seconds
- Commands: 60 seconds (configurable)
- Git operations: 10 seconds
- Project analysis: 30 seconds

## Tips & Tricks

### 1. Always use absolute paths
```json
{"tool": "read_file", "params": {"path": "/absolute/path/file.txt"}}
```

### 2. Set appropriate timeouts for long commands
```json
{"tool": "run_command", "params": {"command": "npm install", "timeout": 300}}
```

### 3. Use patterns for efficient searching
```json
{"tool": "search_files", "params": {"directory": "src", "pattern": "*.test.ts", "file_type": "file"}}
```

### 4. Limit recursion depth for large projects
```json
{"tool": "list_directory", "params": {"path": ".", "recursive": true, "max_depth": 2}}
```

### 5. Pass environment variables to commands
```json
{"tool": "run_command", "params": {"command": "npm run build", "env": {"NODE_ENV": "production"}}}
```

### 6. Use append mode for logs
```json
{"tool": "write_file", "params": {"path": "log.txt", "content": "New line\n", "append": true}}
```

### 7. Check file info before operations
```json
{"tool": "get_file_info", "params": {"path": "file.txt"}}
```

### 8. Use force flag for directory deletion
```json
{"tool": "delete_file", "params": {"path": "dir", "force": true}}
```

## Troubleshooting

| Issue | Solution |
|-------|----------|
| "File not found" | Check path exists, use absolute paths |
| Command timeout | Increase timeout parameter |
| Permission denied | Check file permissions, run with right user |
| Git command fails | Ensure git installed, in git repo |
| Server won't start | Check Python 3.8+, install requirements |

## Performance Benchmarks

- Read small file: <10ms
- List 100 files: <50ms
- Search 1000 files: <200ms
- Run simple command: <100ms
- Git status: <500ms
- Project analysis: <1s

## Security Checklist

- [ ] Review autoApprove list
- [ ] Use absolute paths only
- [ ] Validate command inputs
- [ ] Monitor command execution
- [ ] Audit file modifications
- [ ] Restrict sensitive paths
- [ ] Use environment variables for secrets
- [ ] Regular security updates

## Integration Examples

### With npm
```json
{"tool": "run_command", "params": {"command": "npm run build"}}
```

### With Python
```json
{"tool": "run_script", "params": {"script_path": "script.py", "args": ["--arg1", "value"]}}
```

### With Docker
```json
{"tool": "run_command", "params": {"command": "docker build -t myapp ."}}
```

### With Git
```json
{"tool": "git_status", "params": {"repo_path": "."}}
```

## File Type Patterns

| Pattern | Matches |
|---------|---------|
| `*.py` | Python files |
| `*.js` | JavaScript files |
| `*.ts` | TypeScript files |
| `*.json` | JSON files |
| `*.md` | Markdown files |
| `*.txt` | Text files |
| `test_*` | Files starting with test_ |
| `*_test.*` | Files with _test in name |

## Environment Variables

Pass to commands:
```json
{
  "tool": "run_command",
  "params": {
    "command": "npm run build",
    "env": {
      "NODE_ENV": "production",
      "DEBUG": "false"
    }
  }
}
```

## Useful Command Examples

```bash
# List files
{"tool": "run_command", "params": {"command": "ls -la"}}

# Count lines
{"tool": "run_command", "params": {"command": "wc -l src/*.py"}}

# Find text
{"tool": "run_command", "params": {"command": "grep -r 'TODO' src"}}

# Check disk usage
{"tool": "run_command", "params": {"command": "du -sh ."}}

# Show git diff
{"tool": "run_command", "params": {"command": "git diff"}}

# Run tests
{"tool": "run_command", "params": {"command": "pytest tests/"}}

# Build project
{"tool": "run_command", "params": {"command": "npm run build"}}

# Deploy
{"tool": "run_command", "params": {"command": "npm run deploy"}}
```

## Next Steps

1. Read `SETUP.md` for detailed setup
2. Check `EXAMPLES.md` for real-world usage
3. Review `ARCHITECTURE.md` for technical details
4. Run `test_client.py` to verify installation
5. Start using in Kiro!

## Support

- Check logs: `python server.py` (stderr output)
- Run tests: `python test_client.py`
- Review examples: `EXAMPLES.md`
- Check architecture: `ARCHITECTURE.md`
