import json
import random
import string
from typing import Callable, Optional
import httpx
from gaze.utils.config import GazeConfigSchema
from gaze.core.interceptor import WorkspaceTools
from gaze.engine.cloud import GitHubAutomationClient

class AutonomousExecutionEngine:
    def __init__(self, config: GazeConfigSchema, log_handler: Callable[[str, str], None]):
        self.config = config
        self.log = log_handler
        self.tools = WorkspaceTools(config.timeout_seconds)
        self.history = []
        self.unique_id = ''.join(random.choices(string.ascii_lowercase + string.digits, k=6))
        self.working_branch = f"{self.config.git_branch_prefix}-{self.unique_id}"
        self._setup_agent_instructions()

    def _setup_agent_instructions(self):
        instructions = (
            "You are GAZE Core Engine, an autonomous engineer capable of terminal modifications.\n"
            "You write real code assets, inspect files, and perform testing suites. Use these JSON tools:\n"
            "{\n"
            "  \"tool\": \"read_file\" | \"write_file\" | \"execute_command\",\n"
            "  \"arguments\": { ... }\n"
            "}\n"
            "When the mission goal is fully finished and confirmed by tests, return your closing explanation "
            "accompanied by the exact string tag token: [MISSION_COMPLETED]"
        )
        self.history.append({"role": "system", "content": instructions})

    async def execute_mission(self, objective: str, target_repo_slug: Optional[str] = None):
        self.log("engine", f"Initializing autonomous operational engine pipeline sequence targeting id: {self.unique_id}")
        self.log("engine", f"Objective Definition: {objective}")
        
        if self.config.github_token:
            github = GitHubAutomationClient(self.config.github_token, self.config.git_remote_target, self.config.git_branch_prefix)
            await github.prepare_repository_state(self.working_branch)
            self.log("git", f"Isolated workspace environment tracking branch initialized: {self.working_branch}")

        self.history.append({"role": "user", "content": f"Task Objective: {objective}"})
        loop = 0
        
        while loop < self.config.max_loops:
            loop += 1
            self.log("engine", f"Cycle execution sequence starting #{loop}...")
            
            response_content = await self._fetch_ai_response()
            if not response_content:
                self.log("engine", "Critical Error: Continuous communication parsing failure. Loop terminating.")
                break
                
            self.log("thought", response_content)
            
            if "[MISSION_COMPLETED]" in response_content:
                self.log("engine", "Target objective verification captured! Mission successfully fulfilled.")
                break
                
            tool_call = self._parse_json_block(response_content)
            if tool_call:
                tool_name = tool_call.get("tool")
                args = tool_call.get("arguments", {})
                
                self.log("tool", f"Running Tool: {tool_name} -> Configuration Parameters: {json.dumps(args)}")
                tool_res = await self._dispatch_tool(tool_name, args)
                self.log("output", f"Tool Output Summary: {tool_res[:300]}")
                
                self.history.append({"role": "user", "content": f"Tool Execution Result Feedback: {tool_res}"})
            else:
                self.history.append({"role": "user", "content": "Error: Invalid tool response format. Please output a valid JSON block."})

        # Finalize and upload changes to GitHub asynchronously if enabled
        if self.config.github_token and self.config.git_auto_commit:
            self.log("git", "Commencing final upstream code publishing sequencing operations...")
            github = GitHubAutomationClient(self.config.github_token, self.config.git_remote_target, self.config.git_branch_prefix)
            
            success, msg = await github.push_and_publish_changes(f"gaze-autonomous-patch: {objective[:50]}", self.working_branch)
            self.log("git", msg)
            
            if success and target_repo_slug:
                self.log("git", "Opening upstream GitHub Pull Request...")
                pr_success, pr_msg = await github.generate_pull_request(
                    repo_slug=target_repo_slug,
                    head_branch=self.working_branch,
                    base_branch="main",
                    title=f"Gaze Autonomous Patch: Unlocked Objective ID {self.unique_id}",
                    body=f"This PR was generated entirely by gaze target agents.\n**Objective:** {objective}"
                )
                self.log("git", pr_msg)

    async def _dispatch_tool(self, name: str, args: dict) -> str:
        if name == "read_file":
            return await self.tools.read_file(args.get("path", ""))
        elif name == "write_file":
            return await self.tools.write_file(args.get("path", ""), args.get("content", ""))
        elif name == "execute_command":
            code, out, err = await self.tools.run_command(args.get("command", ""))
            return f"Exit Code: {code}\nSTDOUT:\n{out}\nSTDERR:\n{err}"
        return f"Error: The selected tool tool system key '{name}' is invalid."

    def _parse_json_block(self, text: str) -> Optional[dict]:
        try:
            if "{" in text and "}" in text:
                start = text.find("{")
                end = text.rfind("}") + 1
                return json.loads(text[start:end])
        except Exception:
            pass
        return None

    async def _fetch_ai_response(self) -> Optional[str]:
        if not self.config.api_key:
            return "Error: Internal engine deployment configuration issue: GAZE_API_KEY field is missing."
            
        url = "https://openrouter.ai/api/v1/chat/completions"
        headers = {
            "Authorization": f"Bearer {self.config.api_key}",
            "Content-Type": "application/json"
        }
        payload = {
            "model": self.config.model,
            "messages": self.history,
            "temperature": 0.1
        }
        
        try:
            async with httpx.AsyncClient() as client:
                res = await client.post(url, headers=headers, json=payload, timeout=60.0)
                if res.status_code == 200:
                    content = res.json()["choices"][0]["message"]["content"]
                    self.history.append({"role": "assistant", "content": content})
                    return content
                return f"Error: API endpoint communication exception returned status code {res.status_code}"
        except Exception as e:
            return f"Error: Connection failure tracing remote model target layer host: {str(e)}"
