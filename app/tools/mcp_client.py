"""
MCP Client for communicating with Model Context Protocol servers.

Spawns server processes and communicates via stdin/stdout JSON-RPC.
"""

import json
import subprocess
import sys
import os
import logging
from typing import Dict, Any, Optional, List, Tuple
from pathlib import Path

logger = logging.getLogger(__name__)


class MCPClient:
    """Client for communicating with MCP servers via subprocess."""
    
    def __init__(self, server_script: str, server_env: Optional[Dict[str, str]] = None):
        """
        Initialize MCP client.
        
        Args:
            server_script: Path to the server script
            server_env: Additional environment variables for server
        """
        self.server_script = Path(server_script)
        self.server_env = server_env or {}
        self.process = None
        
        if not self.server_script.exists():
            raise FileNotFoundError(f"Server script not found: {self.server_script}")
    
    def start_server(self) -> bool:
        """Start the MCP server process."""
        try:
            # Prepare environment
            env = os.environ.copy()
            env.update(self.server_env)
            
            # Start server process
            self.process = subprocess.Popen(
                [sys.executable, str(self.server_script)],
                stdin=subprocess.PIPE,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True,
                env=env,
                bufsize=0  # Unbuffered for real-time communication
            )
            
            logger.info(f"Started MCP server: {self.server_script}")
            return True
            
        except Exception as e:
            logger.error(f"Failed to start server: {e}")
            return False
    
    def stop_server(self):
        """Stop the MCP server process."""
        if self.process:
            try:
                self.process.terminate()
                self.process.wait(timeout=5)
                logger.info("MCP server stopped")
            except subprocess.TimeoutExpired:
                self.process.kill()
                logger.warning("MCP server forcefully killed")
            except Exception as e:
                logger.error(f"Error stopping server: {e}")
            finally:
                self.process = None
    
    def call_method(self, method: str, params: Dict[str, Any] = None) -> Dict[str, Any]:
        """
        Call a method on the MCP server.
        
        Args:
            method: Method name to call
            params: Parameters for the method
            
        Returns:
            Response from server
        """
        if not self.process:
            if not self.start_server():
                return {"error": "Failed to start MCP server"}
        
        try:
            # Prepare JSON-RPC request
            request = {
                "method": method,
                "params": params or {}
            }
            
            # Send request to server
            request_json = json.dumps(request) + "\n"
            self.process.stdin.write(request_json)
            self.process.stdin.flush()
            
            # Read response from server
            response_line = self.process.stdout.readline()
            if not response_line:
                return {"error": "No response from server"}
            
            response = json.loads(response_line.strip())
            return response.get("result", response)
            
        except json.JSONDecodeError as e:
            return {"error": f"Invalid JSON response: {e}"}
        except Exception as e:
            return {"error": f"Communication error: {e}"}
    
    def __enter__(self):
        """Context manager entry."""
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        """Context manager exit."""
        self.stop_server()


class GitHubMCPClient:
    """Specialized client for GitHub MCP server."""
    
    def __init__(self, github_token: Optional[str] = None):
        """Initialize GitHub MCP client."""
        server_script = Path(__file__).parent.parent / "mcp_servers" / "github_server.py"
        
        # Prepare environment with GitHub token
        server_env = {}
        if github_token:
            server_env["GITHUB_TOKEN"] = github_token
        elif "GITHUB_TOKEN" in os.environ:
            server_env["GITHUB_TOKEN"] = os.environ["GITHUB_TOKEN"]
        
        self.client = MCPClient(str(server_script), server_env)
    
    def create_repo_with_files(
        self, 
        name: str, 
        description: str = "", 
        files: List[Tuple[str, str]] = None,
        private: bool = True
    ) -> Dict[str, Any]:
        """
        Create repository with files via MCP server.
        
        Args:
            name: Repository name
            description: Repository description  
            files: List of (path, content) tuples
            private: Whether repo should be private
            
        Returns:
            Response with repo_url or error
        """
        params = {
            "name": name,
            "description": description,
            "files": files or [],
            "private": private
        }
        
        return self.client.call_method("create_repo_with_files", params)
    
    def list_repos(self, limit: int = 10) -> Dict[str, Any]:
        """List repositories via MCP server."""
        return self.client.call_method("list_repos", {"limit": limit})
    
    def start(self):
        """Start the MCP client."""
        return self.client.start_server()
    
    def stop(self):
        """Stop the MCP client."""
        self.client.stop_server()
    
    def __enter__(self):
        """Context manager entry."""
        self.start()
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        """Context manager exit."""
        self.stop()


# Example usage
if __name__ == "__main__":
    # Test the GitHub MCP client
    with GitHubMCPClient() as github_client:
        # List repos
        repos = github_client.list_repos(limit=5)
        print("Repositories:", json.dumps(repos, indent=2))
        
        # Create a test repo (uncomment to test)
        # result = github_client.create_repo_with_files(
        #     name="test-mcp-repo",
        #     description="Test repository created via MCP",
        #     files=[("README.md", "# Test Repository\n\nCreated via MCP server.")]
        # )
        # print("Create result:", json.dumps(result, indent=2))
