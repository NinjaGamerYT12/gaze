import os
import asyncio
import pathlib
from typing import Tuple

class WorkspaceTools:
    def __init__(self, timeout_seconds: int = 45):
        self.workspace = pathlib.Path(".").resolve()
        self.timeout = timeout_seconds

    def _verify_path(self, target_path: str) -> pathlib.Path:
        resolved = pathlib.Path(self.workspace / target_path).resolve()
        if not str(resolved).startswith(str(self.workspace)):
            raise PermissionError(f"Security Sandbox Breach Blocked: {target_path}")
        return resolved

    async def read_file(self, path: str) -> str:
        try:
            safe_path = self._verify_path(path)
            if not safe_path.is_file():
                return f"Error: File not found at {path}"
            return safe_path.read_text(encoding="utf-8", errors="replace")
        except Exception as e:
            return f"Error reading file: {str(e)}"

    async def write_file(self, path: str, content: str) -> str:
        try:
            safe_path = self._verify_path(path)
            safe_path.parent.mkdir(parents=True, exist_ok=True)
            safe_path.write_text(content, encoding="utf-8")
            return f"Success: File written perfectly to {path}"
        except Exception as e:
            return f"Error writing file: {str(e)}"

    async def run_command(self, command: str) -> Tuple[int, str, str]:
        try:
            proc = await asyncio.create_subprocess_shell(
                command,
                cwd=str(self.workspace),
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.PIPE
            )
            try:
                stdout, stderr = await asyncio.wait_for(proc.communicate(), timeout=self.timeout)
                return (proc.returncode or 0, stdout.decode().strip(), stderr.decode().strip())
            except asyncio.TimeoutError:
                try:
                    proc.kill()
                except ProcessLookupError:
                    pass
                return (-9, "", f"Command timed out after {self.timeout} seconds.")
        except Exception as e:
            return (-1, "", f"Command execution exception: {str(e)}")
