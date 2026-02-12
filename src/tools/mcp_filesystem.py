from dataclasses import dataclass
from typing import Dict, Any
from pathlib import Path
import os
import json
import requests


@dataclass
class MCPFileSystemConfig:
    base_url: str
    token: str | None = None


class FileSystemMCPClient:
    """Minimal MCP filesystem client.

    Expects a MCP server exposing a tools/call endpoint that accepts:
    {"name": "write_file", "arguments": {"path": "...", "content": "..."}}
    """

    def __init__(self, config: MCPFileSystemConfig) -> None:
        self.config = config

    @staticmethod
    def from_env() -> "FileSystemMCPClient | None":
        base_url = os.getenv("MCP_FS_URL", "").strip()
        if not base_url:
            return None
        token = os.getenv("MCP_FS_TOKEN")
        return FileSystemMCPClient(MCPFileSystemConfig(base_url=base_url, token=token))

    def write_file(self, path: Path, content: str) -> Dict[str, Any]:
        url = self.config.base_url.rstrip("/") + "/tools/call"
        payload = {
            "name": "write_file",
            "arguments": {"path": str(path), "content": content},
        }
        headers = {"Content-Type": "application/json"}
        if self.config.token:
            headers["Authorization"] = f"Bearer {self.config.token}"
        response = requests.post(url, headers=headers, data=json.dumps(payload), timeout=30)
        response.raise_for_status()
        return response.json()
