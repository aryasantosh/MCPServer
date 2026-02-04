# MCP Server Usage Examples

## Real-World Scenarios

### 1. Automated Code Review & Formatting

```json
{"tool": "search_files", "params": {"directory": "src", "pattern": "*.py", "file_type": "file"}}
{"tool": "read_file", "params": {"path": "src/main.py"}}
{"tool": "run_command", "params": {"command": "black src/main.py"}}
{"tool": "run_command", "params": {"command": "pylint src/main.py"}}
```

### 2. Build & Deploy Pipeline

```json
{"tool": "git_status", "params": {"repo_path": "."}}
{"tool": "run_command", "params": {"command": "npm install", "timeout": 120}}
{"tool": "run_command", "params": {"command": "npm run build", "timeout": 120}}
{"tool": "run_command", "params": {"command": "npm run test", "timeout": 60}}
{"tool": "analyze_project", "params": {"root_path": "dist"}}
```

### 3. Project Migration

```json
{"tool": "analyze_project", "params": {"root_path": "."}}
{"tool": "list_directory", "params": {"path": ".", "recursive": true, "max_depth": 3}}
{"tool": "copy_file", "params": {"source": "src", "destination": "src_backup"}}
{"tool": "search_files", "params": {"directory": "src", "pattern": "*.js"}}
{"tool": "read_file", "params": {"path": "package.json"}}
{"tool": "write_file", "params": {"path": "migration_report.md", "content": "# Migration Report\n..."}}
```

### 4. Configuration Management

```json
{"tool": "search_files", "params": {"directory": ".", "pattern": "*.env*"}}
{"tool": "read_file", "params": {"path": ".env.example"}}
{"tool": "write_file", "params": {"path": ".env", "content": "DATABASE_URL=...\nAPI_KEY=..."}}
{"tool": "run_command", "params": {"command": "source .env && npm start"}}
```

### 5. Documentation Generation

```json
{"tool": "search_files", "params": {"directory": "src", "pattern": "*.ts", "file_type": "file"}}
{"tool": "read_file", "params": {"path": "src/api.ts"}}
{"tool": "run_command", "params": {"command": "typedoc src --out docs"}}
{"tool": "write_file", "params": {"path": "docs/README.md", "content": "# API Documentation\n..."}}
```

### 6. Database Migration

```json
{"tool": "list_directory", "params": {"path": "migrations", "recursive": false}}
{"tool": "search_files", "params": {"directory": "migrations", "pattern": "*.sql"}}
{"tool": "read_file", "params": {"path": "migrations/001_init.sql"}}
{"tool": "run_command", "params": {"command": "psql -f migrations/001_init.sql", "timeout": 30}}
{"tool": "write_file", "params": {"path": "migration_log.txt", "content": "Migration completed at..."}}
```

### 7. Dependency Audit

```json
{"tool": "read_file", "params": {"path": "package.json"}}
{"tool": "run_command", "params": {"command": "npm audit", "timeout": 60}}
{"tool": "run_command", "params": {"command": "npm outdated"}}
{"tool": "write_file", "params": {"path": "audit_report.json", "content": "{...}"}}
```

### 8. Log Analysis

```json
{"tool": "search_files", "params": {"directory": "logs", "pattern": "*.log"}}
{"tool": "read_file", "params": {"path": "logs/error.log"}}
{"tool": "run_command", "params": {"command": "grep ERROR logs/error.log | wc -l"}}
{"tool": "write_file", "params": {"path": "logs/summary.txt", "content": "Error count: ..."}}
```

### 9. Git Workflow Automation

```json
{"tool": "git_status", "params": {"repo_path": "."}}
{"tool": "git_log", "params": {"repo_path": ".", "limit": 20}}
{"tool": "run_command", "params": {"command": "git add ."}}
{"tool": "run_command", "params": {"command": "git commit -m 'Automated update'"}}
{"tool": "run_command", "params": {"command": "git push origin main"}}
```

### 10. Performance Profiling

```json
{"tool": "run_command", "params": {"command": "node --prof app.js", "timeout": 120}}
{"tool": "run_command", "params": {"command": "node --prof-process isolate-*.log > profile.txt"}}
{"tool": "read_file", "params": {"path": "profile.txt"}}
{"tool": "write_file", "params": {"path": "performance_report.md", "content": "# Performance Analysis\n..."}}
```

## Agent Prompt Examples

### Example 1: Code Quality Check
```
Analyze the project structure using analyze_project.
Search for all Python files in src directory.
For each file, read it and check for common issues.
Generate a quality report.
```

### Example 2: Automated Testing
```
List all test files in the tests directory.
Run the test suite using run_command with pytest.
If tests fail, read the error logs.
Generate a test report with results.
```

### Example 3: Deployment Verification
```
Check git status to ensure clean working directory.
Build the project using npm run build.
Verify build artifacts exist in dist folder.
Run smoke tests.
Generate deployment checklist.
```

### Example 4: Documentation Update
```
Search for all markdown files in docs.
Read the main README.
Update it with current project statistics.
Search for outdated references.
Generate a documentation audit report.
```

### Example 5: Security Audit
```
Search for sensitive files (.env, secrets, keys).
Check git history for accidental commits.
Scan for hardcoded credentials in source files.
Generate security report with findings.
```

## Chained Operations

### Multi-Step Build & Test
```
1. run_command: npm install
2. run_command: npm run lint
3. run_command: npm run build
4. run_command: npm run test
5. analyze_project: check dist folder
6. write_file: create build_report.json
```

### File Processing Pipeline
```
1. search_files: find all CSV files
2. read_file: read each CSV
3. run_command: process with Python script
4. write_file: save results
5. copy_file: backup originals
```

### Project Cleanup
```
1. search_files: find temp files
2. list_directory: show structure
3. delete_file: remove temp files
4. run_command: clear cache
5. analyze_project: verify cleanup
```

## Error Handling Patterns

### Safe File Operations
```
1. get_file_info: verify file exists
2. copy_file: create backup
3. write_file: make changes
4. read_file: verify changes
```

### Command Execution with Fallback
```
1. run_command: try primary command
2. If error, run_command: try alternative
3. write_file: log result
```

### Graceful Degradation
```
1. search_files: find files
2. For each file:
   - read_file: try to read
   - If error, skip and continue
3. write_file: report results
```

## Performance Optimization

### Efficient Directory Traversal
```json
{"tool": "list_directory", "params": {"path": ".", "recursive": true, "max_depth": 2}}
```
Instead of:
```json
{"tool": "list_directory", "params": {"path": ".", "recursive": true, "max_depth": 10}}
```

### Targeted File Search
```json
{"tool": "search_files", "params": {"directory": "src", "pattern": "*.test.ts", "file_type": "file"}}
```
Instead of:
```json
{"tool": "list_directory", "params": {"path": ".", "recursive": true}}
```

### Batch Operations
```
1. search_files: get all files
2. For each file: read_file (parallel if possible)
3. write_file: combined results
```

## Integration Patterns

### With CI/CD
```
run_command: trigger build
analyze_project: verify output
write_file: create report
run_command: upload artifacts
```

### With Monitoring
```
run_command: collect metrics
write_file: save to log
search_files: find old logs
delete_file: cleanup old logs
```

### With Notifications
```
run_command: execute task
read_file: get results
write_file: format message
run_command: send notification
```
