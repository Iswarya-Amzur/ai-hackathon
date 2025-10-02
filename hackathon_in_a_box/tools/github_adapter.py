"""
GitHub integration adapter for repository management and code artifacts.

Provides functionality to create repositories, manage issues, and upload code
with graceful fallbacks when GitHub integration is not available.
"""

import logging
from pathlib import Path
from typing import Dict, List, Optional, Any
import json

try:
    from github import Github
    from github.Repository import Repository
    GITHUB_AVAILABLE = True
except ImportError:
    GITHUB_AVAILABLE = False
    Github = None
    Repository = None

from ..config import GitHubConfig

logger = logging.getLogger(__name__)


class GitHubAdapter:
    """
    GitHub API adapter with fallback functionality.
    
    Provides repository management, issue tracking, and code upload capabilities.
    Falls back to local file operations when GitHub API is not available.
    """
    
    def __init__(self, config: GitHubConfig):
        """
        Initialize GitHub adapter.
        
        Args:
            config: GitHub configuration
        """
        self.config = config
        self.client = None
        self.available = False
        
        if GITHUB_AVAILABLE and config.token:
            try:
                self.client = Github(config.token)
                # Test connection
                self.client.get_user()
                self.available = True
                logger.info("GitHub integration initialized successfully")
            except Exception as e:
                logger.warning(f"GitHub integration failed: {e}")
                self.available = False
        else:
            if not GITHUB_AVAILABLE:
                logger.warning("PyGithub not installed - GitHub integration disabled")
            elif not config.token:
                logger.warning("GitHub token not provided - GitHub integration disabled")
    
    def create_repository(
        self,
        name: str,
        description: str = "",
        private: bool = False
    ) -> Optional[str]:
        """
        Create a new GitHub repository.
        
        Args:
            name: Repository name
            description: Repository description
            private: Whether repository should be private
            
        Returns:
            Repository URL if successful, None otherwise
        """
        if not self.available:
            logger.info(f"GitHub not available - would create repository: {name}")
            return None
        
        try:
            user = self.client.get_user()
            repo = user.create_repo(
                name=name,
                description=description,
                private=private,
                auto_init=True
            )
            logger.info(f"Created GitHub repository: {repo.html_url}")
            return repo.html_url
        except Exception as e:
            logger.error(f"Failed to create GitHub repository: {e}")
            return None
    
    def upload_files(
        self,
        repo_name: str,
        files: Dict[str, str],
        commit_message: str = "Upload hackathon files"
    ) -> bool:
        """
        Upload files to a GitHub repository.
        
        Args:
            repo_name: Repository name
            files: Dictionary of file_path -> content
            commit_message: Commit message
            
        Returns:
            True if successful, False otherwise
        """
        if not self.available:
            logger.info(f"GitHub not available - would upload {len(files)} files to {repo_name}")
            return False
        
        try:
            user = self.client.get_user()
            repo = user.get_repo(repo_name)
            
            for file_path, content in files.items():
                try:
                    repo.create_file(
                        path=file_path,
                        message=commit_message,
                        content=content
                    )
                    logger.debug(f"Uploaded file: {file_path}")
                except Exception as e:
                    logger.warning(f"Failed to upload {file_path}: {e}")
            
            logger.info(f"Uploaded {len(files)} files to {repo_name}")
            return True
        except Exception as e:
            logger.error(f"Failed to upload files to repository: {e}")
            return False
    
    def create_issue(
        self,
        repo_name: str,
        title: str,
        body: str,
        labels: Optional[List[str]] = None
    ) -> Optional[str]:
        """
        Create an issue in a GitHub repository.
        
        Args:
            repo_name: Repository name
            title: Issue title
            body: Issue body
            labels: Optional issue labels
            
        Returns:
            Issue URL if successful, None otherwise
        """
        if not self.available:
            logger.info(f"GitHub not available - would create issue: {title}")
            return None
        
        try:
            user = self.client.get_user()
            repo = user.get_repo(repo_name)
            
            issue = repo.create_issue(
                title=title,
                body=body,
                labels=labels or []
            )
            logger.info(f"Created GitHub issue: {issue.html_url}")
            return issue.html_url
        except Exception as e:
            logger.error(f"Failed to create GitHub issue: {e}")
            return None
    
    def save_fallback_data(
        self,
        output_dir: Path,
        data: Dict[str, Any]
    ) -> None:
        """
        Save GitHub-related data to local files when GitHub is not available.
        
        Args:
            output_dir: Output directory
            data: Data to save
        """
        github_dir = output_dir / "github_fallback"
        github_dir.mkdir(exist_ok=True)
        
        # Save repository information
        if "repository" in data:
            with open(github_dir / "repository.json", "w") as f:
                json.dump(data["repository"], f, indent=2)
        
        # Save issues
        if "issues" in data:
            with open(github_dir / "issues.json", "w") as f:
                json.dump(data["issues"], f, indent=2)
        
        # Save file upload information
        if "files" in data:
            with open(github_dir / "files.json", "w") as f:
                json.dump(data["files"], f, indent=2)
        
        logger.info(f"Saved GitHub fallback data to {github_dir}")
    
    def get_status(self) -> Dict[str, Any]:
        """
        Get GitHub adapter status information.
        
        Returns:
            Status dictionary
        """
        return {
            "available": self.available,
            "has_token": bool(self.config.token),
            "github_installed": GITHUB_AVAILABLE,
            "organization": self.config.organization
        }
