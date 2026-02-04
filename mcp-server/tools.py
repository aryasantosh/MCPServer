import os
import subprocess
import json
import shutil
import stat
from pathlib import Path
from typing import Any, Optional
from datetime import datetime


class FileSystemTools:
    """Tools for file system operations"""
    
    @staticmethod
    def read_file(path: str, encoding: str = "utf-8") -> dict[str, Any]:
        """Read file contents with encoding support"""
        try:
            full_path = Path(path).resolve()
            if not full_path.exists():
                return {"error": f"File not found: {path}"}
            if not full_path.is_file():
                return {"error": f"Not a file: {path}"}
            
            with open(full_path, 'r', encoding=encoding) as f:
                content = f.read()
            
            return {
                "success": True,
                "content": content,
                "path": str(full_path),
                "size": full_path.stat().st_size,
                "encoding": encoding
            }
        except Exception as e:
            return {"error": str(e)}
    
    @staticmethod
    def write_file(path: str, content: str, append: bool = False) -> dict[str, Any]:
        """Write or append content to file"""
        try:
            full_path = Path(path).resolve()
            full_path.parent.mkdir(parents=True, exist_ok=True)
            
            mode = 'a' if append else 'w'
            with open(full_path, mode) as f:
                f.write(content)
            
            return {
                "success": True,
                "path": str(full_path),
                "mode": "appended" if append else "written",
                "size": full_path.stat().st_size
            }
        except Exception as e:
            return {"error": str(e)}
    
    @staticmethod
    def list_directory(path: str = ".", recursive: bool = False, max_depth: int = 3) -> dict[str, Any]:
        """List directory contents with optional recursion"""
        try:
            full_path = Path(path).resolve()
            if not full_path.exists():
                return {"error": f"Directory not found: {path}"}
            if not full_path.is_dir():
                return {"error": f"Not a directory: {path}"}
            
            items = []
            
            def walk_dir(current_path: Path, depth: int = 0):
                if depth > max_depth:
                    return
                
                try:
                    for item in sorted(current_path.iterdir()):
                        item_info = {
                            "name": item.name,
                            "type": "directory" if item.is_dir() else "file",
                            "path": str(item),
                            "depth": depth
                        }
                        
                        if item.is_file():
                            item_info["size"] = item.stat().st_size
                        
                        items.append(item_info)
                        
                        if recursive and item.is_dir() and depth < max_depth:
                            walk_dir(item, depth + 1)
                except PermissionError:
                    pass
            
            walk_dir(full_path)
            
            return {
                "success": True,
                "items": items,
                "path": str(full_path),
                "count": len(items),
                "recursive": recursive
            }
        except Exception as e:
            return {"error": str(e)}
    
    @staticmethod
    def delete_file(path: str, force: bool = False) -> dict[str, Any]:
        """Delete a file or directory"""
        try:
            full_path = Path(path).resolve()
            if not full_path.exists():
                return {"error": f"Path not found: {path}"}
            
            if full_path.is_dir():
                if force:
                    shutil.rmtree(full_path)
                else:
                    full_path.rmdir()
            else:
                full_path.unlink()
            
            return {"success": True, "path": str(full_path), "deleted": True}
        except Exception as e:
            return {"error": str(e)}
    
    @staticmethod
    def copy_file(source: str, destination: str) -> dict[str, Any]:
        """Copy file or directory"""
        try:
            src_path = Path(source).resolve()
            dst_path = Path(destination).resolve()
            
            if not src_path.exists():
                return {"error": f"Source not found: {source}"}
            
            dst_path.parent.mkdir(parents=True, exist_ok=True)
            
            if src_path.is_dir():
                shutil.copytree(src_path, dst_path, dirs_exist_ok=True)
            else:
                shutil.copy2(src_path, dst_path)
            
            return {"success": True, "source": str(src_path), "destination": str(dst_path)}
        except Exception as e:
            return {"error": str(e)}
    
    @staticmethod
    def move_file(source: str, destination: str) -> dict[str, Any]:
        """Move or rename file/directory"""
        try:
            src_path = Path(source).resolve()
            dst_path = Path(destination).resolve()
            
            if not src_path.exists():
                return {"error": f"Source not found: {source}"}
            
            dst_path.parent.mkdir(parents=True, exist_ok=True)
            shutil.move(str(src_path), str(dst_path))
            
            return {"success": True, "source": str(src_path), "destination": str(dst_path)}
        except Exception as e:
            return {"error": str(e)}
    
    @staticmethod
    def get_file_info(path: str) -> dict[str, Any]:
        """Get detailed file/directory information"""
        try:
            full_path = Path(path).resolve()
            if not full_path.exists():
                return {"error": f"Path not found: {path}"}
            
            stat_info = full_path.stat()
            
            info = {
                "success": True,
                "path": str(full_path),
                "name": full_path.name,
                "type": "directory" if full_path.is_dir() else "file",
                "size": stat_info.st_size,
                "created": datetime.fromtimestamp(stat_info.st_ctime).isoformat(),
                "modified": datetime.fromtimestamp(stat_info.st_mtime).isoformat(),
                "permissions": oct(stat_info.st_mode)[-3:],
                "is_symlink": full_path.is_symlink()
            }
            
            if full_path.is_dir():
                info["item_count"] = len(list(full_path.iterdir()))
            
            return info
        except Exception as e:
            return {"error": str(e)}
    
    @staticmethod
    def search_files(directory: str, pattern: str, file_type: str = "all") -> dict[str, Any]:
        """Search for files matching pattern"""
        try:
            full_path = Path(directory).resolve()
            if not full_path.exists():
                return {"error": f"Directory not found: {directory}"}
            
            matches = []
            for item in full_path.rglob(pattern):
                if file_type == "file" and not item.is_file():
                    continue
                if file_type == "dir" and not item.is_dir():
                    continue
                
                matches.append({
                    "path": str(item),
                    "name": item.name,
                    "type": "directory" if item.is_dir() else "file"
                })
            
            return {
                "success": True,
                "pattern": pattern,
                "matches": matches,
                "count": len(matches)
            }
        except Exception as e:
            return {"error": str(e)}


class CommandTools:
    """Tools for command execution"""
    
    @staticmethod
    def run_command(command: str, cwd: str = None, timeout: int = 60, env: dict = None) -> dict[str, Any]:
        """Execute a shell command with enhanced options"""
        try:
            exec_env = os.environ.copy()
            if env:
                exec_env.update(env)
            
            result = subprocess.run(
                command,
                shell=True,
                cwd=cwd or os.getcwd(),
                capture_output=True,
                text=True,
                timeout=timeout,
                env=exec_env
            )
            
            return {
                "success": result.returncode == 0,
                "command": command,
                "stdout": result.stdout,
                "stderr": result.stderr,
                "returncode": result.returncode,
                "cwd": cwd or os.getcwd()
            }
        except subprocess.TimeoutExpired:
            return {"error": f"Command timed out after {timeout} seconds", "command": command}
        except Exception as e:
            return {"error": str(e), "command": command}
    
    @staticmethod
    def run_script(script_path: str, args: list = None, cwd: str = None) -> dict[str, Any]:
        """Execute a script file with arguments"""
        try:
            full_path = Path(script_path).resolve()
            if not full_path.exists():
                return {"error": f"Script not found: {script_path}"}
            
            cmd = f"python {full_path}" if script_path.endswith('.py') else str(full_path)
            if args:
                cmd += " " + " ".join(args)
            
            return CommandTools.run_command(cmd, cwd)
        except Exception as e:
            return {"error": str(e)}


class GitTools:
    """Tools for Git operations"""
    
    @staticmethod
    def git_status(repo_path: str = ".") -> dict[str, Any]:
        """Get git repository status"""
        try:
            result = subprocess.run(
                "git status --porcelain",
                shell=True,
                cwd=repo_path,
                capture_output=True,
                text=True,
                timeout=10
            )
            
            if result.returncode != 0:
                return {"error": "Not a git repository or git not available"}
            
            changes = []
            for line in result.stdout.strip().split('\n'):
                if line:
                    changes.append({"status": line[:2], "file": line[3:]})
            
            return {"success": True, "changes": changes, "count": len(changes)}
        except Exception as e:
            return {"error": str(e)}
    
    @staticmethod
    def git_log(repo_path: str = ".", limit: int = 10) -> dict[str, Any]:
        """Get git commit history"""
        try:
            result = subprocess.run(
                f"git log --oneline -n {limit}",
                shell=True,
                cwd=repo_path,
                capture_output=True,
                text=True,
                timeout=10
            )
            
            if result.returncode != 0:
                return {"error": "Failed to get git log"}
            
            commits = []
            for line in result.stdout.strip().split('\n'):
                if line:
                    parts = line.split(' ', 1)
                    commits.append({"hash": parts[0], "message": parts[1] if len(parts) > 1 else ""})
            
            return {"success": True, "commits": commits}
        except Exception as e:
            return {"error": str(e)}


class ProjectTools:
    """Tools for project analysis and management"""
    
    @staticmethod
    def analyze_project(root_path: str = ".") -> dict[str, Any]:
        """Analyze project structure and statistics"""
        try:
            root = Path(root_path).resolve()
            
            stats = {
                "total_files": 0,
                "total_dirs": 0,
                "file_types": {},
                "total_size": 0
            }
            
            for item in root.rglob("*"):
                if item.is_file():
                    stats["total_files"] += 1
                    ext = item.suffix or "no_extension"
                    stats["file_types"][ext] = stats["file_types"].get(ext, 0) + 1
                    stats["total_size"] += item.stat().st_size
                elif item.is_dir():
                    stats["total_dirs"] += 1
            
            return {
                "success": True,
                "path": str(root),
                "stats": stats
            }
        except Exception as e:
            return {"error": str(e)}
