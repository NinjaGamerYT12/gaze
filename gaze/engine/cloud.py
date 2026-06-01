import asyncio
import httpx
from typing import Tuple, Dict, Any
from gaze.core.interceptor import WorkspaceTools

class GitHubAutomationClient:
    def __init__(self, token: str, remote_name: str = "origin", branch_prefix: str = "gaze-autonomous-patch"):
        self.token = token
        self.remote_name = remote_name
        self.branch_prefix = branch_prefix
        self.tools = WorkspaceTools()

    async def prepare_repository_state(self, branch_name: str) -> bool:
        # Guarantee repository initialization parameters
        await self.tools.run_command("git init")
        code, stdout, _ = await self.tools.run_command(f"git checkout -b {branch_name}")
        if code != 0:
            await self.tools.run_command(f"git checkout {branch_name}")
        return True

    async def push_and_publish_changes(self, commit_message: str, branch_name: str) -> Tuple[bool, str]:
        await self.tools.run_command("git add .")
        code, stdout, stderr = await self.tools.run_command(f'git commit -m "{commit_message}"')
        if "nothing to commit" in stdout or "nothing added to commit" in stdout:
            return True, "No local file workspace alterations detected. Commit omitted."

        # Intercept and append tokens to remote tracking headers for flawless authentication
        _, remote_url_raw, _ = await self.tools.run_command(f"git remote get-url {self.remote_name}")
        remote_url = remote_url_raw.strip()
        
        if "github.com" in remote_url and not self.token in remote_url:
            if remote_url.startswith("https://"):
                authenticated_url = remote_url.replace("https://", f"https://x-access-token:{self.token}@")
                await self.tools.run_command(f"git remote set-url {self.remote_name} {authenticated_url}")

        push_code, _, push_err = await self.tools.run_command(f"git push {self.remote_name} {branch_name} --force")
        if push_code != 0:
            return False, f"Git push upstream execution error: {push_err}"
        return True, "Workspace changes pushed to GitHub successfully."

    async def generate_pull_request(self, repo_slug: str, head_branch: str, base_branch: str, title: str, body: str) -> Tuple[bool, str]:
        if not self.token:
            return False, "GitHub platform authentication token parameter missing."
        
        url = f"https://api.github.com/v1/repos/{repo_slug}/pulls"
        headers = {
            "Authorization": f"token {self.token}",
            "Accept": "application/vnd.github.v3+json",
            "Content-Type": "application/json"
        }
        payload = {
            "title": title,
            "body": body,
            "head": head_branch,
            "base": base_branch
        }
        
        async with httpx.AsyncClient() as client:
            try:
                res = await client.post(url, headers=headers, json=payload, timeout=30.0)
                if res.status_code in [201, 200]:
                    pr_url = res.json().get("html_url", "")
                    return True, f"Pull Request successfully opened online: {pr_url}"
                else:
                    return False, f"GitHub Rest API Error ({res.status_code}): {res.text}"
            except Exception as e:
                return False, f"Failed connection request routing to GitHub: {str(e)}"
