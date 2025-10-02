#!/usr/bin/env python3
"""
GitHub MCP Server - JSON-RPC style server for GitHub operations.

Reads JSON-RPC requests from stdin and writes responses to stdout.
Supports GitHub repository creation and file management operations.
"""

import sys
import json
import os
import logging
from typing import Dict, Any, List, Tuple

# Configure logging to stderr so it doesn't interfere with JSON-RPC
logging.basicConfig(
    stream=sys.stderr,
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

try:
    from github import Github, GithubException
    GITHUB_AVAILABLE = True
except ImportError:
    logger.error("PyGithub not available. Install with: pip install PyGithub")
    GITHUB_AVAILABLE = False


class GitHubMCPServer:
    """MCP Server for GitHub operations."""
    
    def __init__(self):
        """Initialize GitHub client from environment variables."""
        self.client = None
        self.user = None
        
        if not GITHUB_AVAILABLE:
            logger.error("GitHub package not available")
            return
            
        token = os.getenv("GITHUB_TOKEN")
        if not token:
            logger.error("GITHUB_TOKEN environment variable required")
            return
            
        try:
            self.client = Github(token)
            self.user = self.client.get_user()
            logger.info(f"GitHub MCP Server initialized for user: {self.user.login}")
        except Exception as e:
            logger.error(f"Failed to initialize GitHub client: {e}")
    
    def create_repo_with_files(self, name: str, description: str = "", files: List[Tuple[str, str]] = None, private: bool = True) -> Dict[str, Any]:
        """
        Create a GitHub repository with initial files.
        
        Args:
            name: Repository name
            description: Repository description
            files: List of (path, content) tuples
            private: Whether repo should be private
            
        Returns:
            Dict with repo_url or error
        """
        if not self.client:
            return {"error": "GitHub client not initialized"}
            
        try:
            # Create repository
            repo = self.user.create_repo(
                name=name,
                description=description or f"Repository: {name}",
                private=private,
                auto_init=False  # We'll add files manually
            )
            
            logger.info(f"Created repository: {repo.html_url}")
            
            # Add files if provided
            if files:
                for file_path, content in files:
                    try:
                        repo.create_file(
                            path=file_path,
                            message=f"Add {file_path}",
                            content=content
                        )
                        logger.info(f"Added file: {file_path}")
                    except Exception as e:
                        logger.warning(f"Failed to add file {file_path}: {e}")
            
            return {
                "repo_url": repo.html_url,
                "clone_url": repo.clone_url,
                "ssh_url": repo.ssh_url,
                "files_added": len(files) if files else 0
            }
            
        except GithubException as e:
            error_msg = f"GitHub API error: {e.data.get('message', str(e))}"
            logger.error(error_msg)
            return {"error": error_msg}
        except Exception as e:
            error_msg = f"Unexpected error: {str(e)}"
            logger.error(error_msg)
            return {"error": error_msg}
    
    def list_repos(self, limit: int = 10) -> Dict[str, Any]:
        """List user repositories."""
        if not self.client:
            return {"error": "GitHub client not initialized"}
            
        try:
            repos = []
            for repo in self.user.get_repos()[:limit]:
                repos.append({
                    "name": repo.name,
                    "url": repo.html_url,
                    "private": repo.private,
                    "description": repo.description
                })
            
            return {"repos": repos}
            
        except Exception as e:
            error_msg = f"Failed to list repos: {str(e)}"
            logger.error(error_msg)
            return {"error": error_msg}
    
    def handle_request(self, request: Dict[str, Any]) -> Dict[str, Any]:
        """Handle incoming JSON-RPC request."""
        method = request.get("method")
        params = request.get("params", {})
        
        logger.info(f"Handling method: {method}")
        
        if method == "create_repo_with_files":
            return self.create_repo_with_files(**params)
        elif method == "list_repos":
            return self.list_repos(**params)
        else:
            return {"error": f"Unknown method: {method}"}


def main():
    """Main server loop - read JSON-RPC requests from stdin."""
    server = GitHubMCPServer()
    
    logger.info("GitHub MCP Server started. Waiting for requests on stdin...")
    
    try:
        for line in sys.stdin:
            line = line.strip()
            if not line:
                continue
                
            try:
                # Parse JSON-RPC request
                request = json.loads(line)
                logger.info(f"Received request: {request.get('method', 'unknown')}")
                
                # Handle request
                result = server.handle_request(request)
                
                # Send response to stdout
                response = {"result": result}
                print(json.dumps(response), flush=True)
                
            except json.JSONDecodeError as e:
                error_response = {"error": f"Invalid JSON: {str(e)}"}
                print(json.dumps(error_response), flush=True)
            except Exception as e:
                error_response = {"error": f"Server error: {str(e)}"}
                print(json.dumps(error_response), flush=True)
                logger.error(f"Unexpected error: {e}")
                
    except KeyboardInterrupt:
        logger.info("Server shutdown requested")
    except Exception as e:
        logger.error(f"Server error: {e}")
    finally:
        logger.info("GitHub MCP Server stopped")


if __name__ == "__main__":
    main()
