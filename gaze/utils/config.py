import os
import pathlib
import yaml
from typing import Optional
from pydantic import BaseModel, Field

class GazeConfigSchema(BaseModel):
    api_key: Optional[str] = Field(default=None, alias="GAZE_API_KEY")
    github_token: Optional[str] = Field(default=None, alias="GITHUB_TOKEN")
    provider: str = Field(default="openrouter")
    model: str = Field(default="anthropic/claude-3.5-sonnet")
    max_loops: int = Field(default=30)
    timeout_seconds: int = Field(default=45)
    git_auto_commit: bool = Field(default=True)
    git_remote_target: str = Field(default="origin")
    git_branch_prefix: str = Field(default="gaze-autonomous-patch")

class ConfigLoader:
    @staticmethod
    def load() -> GazeConfigSchema:
        raw_data = {}
        config_path = pathlib.Path(".gazerc.yaml")
        
        if config_path.exists():
            try:
                with open(config_path, "r") as f:
                    file_content = yaml.safe_load(f)
                    if file_content and "gaze" in file_content:
                        raw_data.update(file_content["gaze"])
            except Exception as e:
                print(f"Warning: Failed to load .gazerc.yaml: {e}")
        
        # Layer environment overrides
        if "GAZE_API_KEY" in os.environ:
            raw_data["api_key"] = os.environ["GAZE_API_KEY"]
        if "GITHUB_TOKEN" in os.environ:
            raw_data["github_token"] = os.environ["GITHUB_TOKEN"]
            
        return GazeConfigSchema(**raw_data)
