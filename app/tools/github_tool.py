"""
GitHub integration tool for repository and file management.
"""

import os
import logging
from typing import List, Tuple

try:
    from github import Github, GithubException
    from github.Repository import Repository
    GITHUB_AVAILABLE = True
except ImportError:
    # Mock classes for when github package is not available
    class Github:
        def __init__(self, *args, **kwargs):
            pass
        def get_user(self):
            return None
    
    class GithubException(Exception):
        pass
    
    class Repository:
        pass
    
    GITHUB_AVAILABLE = False


logger = logging.getLogger(__name__)


class GitHubTool:
    """Tool for creating and managing GitHub repositories."""
    
    def __init__(self):
        """
        Initialize GitHub client with environment variables.
        
        Raises:
            ValueError: If GITHUB_TOKEN is not set
        """
        if not GITHUB_AVAILABLE:
            self.enabled = False
            logger.warning("GitHub package not available. GitHub integration disabled.")
            return
            
        self.token = os.getenv("GITHUB_TOKEN")
        if not self.token:
            self.enabled = False
            logger.warning(
                "GITHUB_TOKEN environment variable is not set. "
                "GitHub integration disabled. Get one at https://github.com/settings/tokens"
            )
            return
        
        self.org = os.getenv("GITHUB_ORG")
        self.default_visibility = os.getenv("GITHUB_DEFAULT_VISIBILITY", "private")
        
        try:
            self.client = Github(self.token)
            # Test authentication
            self.user = self.client.get_user()
            self.enabled = True
            logger.info(f"Authenticated as GitHub user: {self.user.login}")
        except Exception as e:
            self.enabled = False
            logger.error(f"Failed to authenticate with GitHub: {e}")
    
    def create_repo_with_files(
        self, 
        name: str, 
        description: str, 
        files: List[Tuple[str, str]]
    ) -> str:
        """
        Create a GitHub repository and populate it with files.
        
        Args:
            name: Repository name
            description: Repository description
            files: List of (file_path, content) tuples
            
        Returns:
            Repository HTML URL
            
        Raises:
            GithubException: If repository creation fails
        """
        try:
            # Determine if creating in org or personal account
            if self.org:
                try:
                    org = self.client.get_organization(self.org)
                    repo = org.create_repo(
                        name=name,
                        description=description,
                        private=(self.default_visibility == "private"),
                        auto_init=True  # Creates initial commit with README
                    )
                    logger.info(f"Created repository in org {self.org}: {repo.html_url}")
                except GithubException as e:
                    if e.status == 404:
                        logger.warning(f"Organization {self.org} not found, creating in personal account")
                        repo = self._create_personal_repo(name, description)
                    else:
                        raise
            else:
                repo = self._create_personal_repo(name, description)
            
            # Add files to repository
            if files:
                self._add_files_to_repo(repo, files)
            
            return repo.html_url
            
        except GithubException as e:
            if e.status == 422 and "name already exists" in str(e.data):
                raise GithubException(
                    status=422,
                    data=f"Repository '{name}' already exists. Please choose a different name."
                )
            else:
                raise GithubException(
                    status=e.status,
                    data=f"Failed to create repository: {e.data}"
                )
        except Exception as e:
            raise Exception(f"Unexpected error creating repository: {e}")
    
    def _create_personal_repo(self, name: str, description: str) -> Repository:
        """Create repository in personal account."""
        repo = self.user.create_repo(
            name=name,
            description=description,
            private=(self.default_visibility == "private"),
            auto_init=True
        )
        logger.info(f"Created personal repository: {repo.html_url}")
        return repo
    
    def _add_files_to_repo(self, repo: Repository, files: List[Tuple[str, str]]) -> None:
        """
        Add files to repository, updating existing files or creating new ones.
        
        Args:
            repo: GitHub repository object
            files: List of (file_path, content) tuples
        """
        for file_path, content in files:
            try:
                # Check if file already exists
                try:
                    existing_file = repo.get_contents(file_path)
                    # File exists, update it
                    repo.update_file(
                        path=file_path,
                        message=f"Update {file_path}",
                        content=content,
                        sha=existing_file.sha
                    )
                    logger.info(f"Updated existing file: {file_path}")
                except GithubException as e:
                    if e.status == 404:
                        # File doesn't exist, create it
                        repo.create_file(
                            path=file_path,
                            message=f"Add {file_path}",
                            content=content
                        )
                        logger.info(f"Created new file: {file_path}")
                    else:
                        raise
                        
            except Exception as e:
                logger.error(f"Failed to add file {file_path}: {e}")
                # Continue with other files rather than failing completely
                continue
