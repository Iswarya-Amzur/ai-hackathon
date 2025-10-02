"""
Configuration management for hackathon_in_a_box.

Handles environment variables, settings validation, and configuration loading.
"""

import os
from pathlib import Path
from typing import Optional
from pydantic import BaseModel, Field, validator
from dotenv import load_dotenv


class GitHubConfig(BaseModel):
    """GitHub integration configuration."""
    token: Optional[str] = None
    organization: Optional[str] = None
    
    @validator('token')
    def mask_token_in_repr(cls, v):
        """Don't expose token in logs/repr."""
        return v
    
    def __repr__(self):
        return f"GitHubConfig(token={'***' if self.token else None}, organization={self.organization})"


class JiraConfig(BaseModel):
    """Jira integration configuration."""
    url: Optional[str] = None
    username: Optional[str] = None
    token: Optional[str] = None
    project_key: Optional[str] = None
    
    @validator('token')
    def mask_token_in_repr(cls, v):
        """Don't expose token in logs/repr."""
        return v
    
    def __repr__(self):
        return f"JiraConfig(url={self.url}, username={self.username}, token={'***' if self.token else None})"


class OpenAIConfig(BaseModel):
    """OpenAI API configuration."""
    api_key: str
    model: str = "gpt-4o-mini"
    temperature: float = 0.7
    max_tokens: int = 4000
    
    @validator('api_key')
    def mask_api_key_in_repr(cls, v):
        """Don't expose API key in logs/repr."""
        return v
    
    def __repr__(self):
        return f"OpenAIConfig(api_key={'***' if self.api_key else None}, model={self.model})"


class Config(BaseModel):
    """Main configuration object."""
    
    # Core settings
    output_dir: Path = Field(default=Path("outputs"))
    log_level: str = Field(default="INFO")
    max_iterations: int = Field(default=5)
    
    # AI configuration
    openai: OpenAIConfig
    
    # External integrations
    github: GitHubConfig = Field(default_factory=GitHubConfig)
    jira: JiraConfig = Field(default_factory=JiraConfig)
    
    # Agent timeouts (in seconds)
    agent_timeout: int = Field(default=300)
    
    # File size limits (in MB)
    max_file_size: int = Field(default=10)
    
    class Config:
        """Pydantic configuration."""
        validate_assignment = True
    
    @classmethod
    def from_env(cls, env_file: Optional[str] = None) -> "Config":
        """
        Load configuration from environment variables.
        
        Args:
            env_file: Optional path to .env file
            
        Returns:
            Config instance
            
        Raises:
            ValueError: If required configuration is missing
        """
        if env_file:
            load_dotenv(env_file)
        else:
            # Try to load from common locations
            for env_path in [".env", "../.env", "../../.env"]:
                if os.path.exists(env_path):
                    load_dotenv(env_path)
                    break
        
        # Validate required OpenAI API key
        openai_api_key = os.getenv("OPENAI_API_KEY")
        if not openai_api_key:
            raise ValueError(
                "OPENAI_API_KEY environment variable is required. "
                "Please set it in your .env file or environment."
            )
        
        return cls(
            # Core settings
            output_dir=Path(os.getenv("OUTPUT_DIR", "outputs")),
            log_level=os.getenv("LOG_LEVEL", "INFO"),
            max_iterations=int(os.getenv("MAX_ITERATIONS", "5")),
            
            # OpenAI configuration
            openai=OpenAIConfig(
                api_key=openai_api_key,
                model=os.getenv("OPENAI_MODEL", "gpt-4o-mini"),
                temperature=float(os.getenv("OPENAI_TEMPERATURE", "0.7")),
                max_tokens=int(os.getenv("OPENAI_MAX_TOKENS", "4000")),
            ),
            
            # GitHub configuration
            github=GitHubConfig(
                token=os.getenv("GITHUB_TOKEN"),
                organization=os.getenv("GITHUB_ORGANIZATION"),
            ),
            
            # Jira configuration
            jira=JiraConfig(
                url=os.getenv("JIRA_URL"),
                username=os.getenv("JIRA_USERNAME"),
                token=os.getenv("JIRA_TOKEN"),
                project_key=os.getenv("JIRA_PROJECT_KEY"),
            ),
            
            # Agent settings
            agent_timeout=int(os.getenv("AGENT_TIMEOUT", "300")),
            max_file_size=int(os.getenv("MAX_FILE_SIZE", "10")),
        )
    
    def ensure_output_dir(self) -> None:
        """Ensure output directory exists."""
        self.output_dir.mkdir(parents=True, exist_ok=True)
    
    def has_github_integration(self) -> bool:
        """Check if GitHub integration is available."""
        return self.github.token is not None
    
    def has_jira_integration(self) -> bool:
        """Check if Jira integration is available."""
        return all([
            self.jira.url,
            self.jira.username,
            self.jira.token
        ])
    
    def get_project_output_dir(self, project_name: str) -> Path:
        """Get output directory for a specific project."""
        project_dir = self.output_dir / project_name.replace(" ", "_").lower()
        project_dir.mkdir(parents=True, exist_ok=True)
        return project_dir


def get_default_config() -> Config:
    """
    Get default configuration from environment variables.
    
    Returns:
        Config: Default configuration instance
    """
    return Config.from_env()
