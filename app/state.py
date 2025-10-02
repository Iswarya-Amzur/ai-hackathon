"""
Pydantic state model for Hackathon in a Box workflow.
"""

from typing import Optional, Dict, List
from pydantic import BaseModel, Field


class HackathonState(BaseModel):
    """State model for tracking hackathon project generation workflow."""
    
    challenge: str
    research: Optional[str] = None
    repo_url: Optional[str] = None
    code_paths: List[str] = Field(default_factory=list)
    design_notes: Optional[str] = None
    design_assets: List[str] = Field(default_factory=list)
    spec_md_path: Optional[str] = None
    slides_path: Optional[str] = None
    epic: Optional[str] = None
    tasks: List[str] = Field(default_factory=list)
    jira_epic_url: Optional[str] = None
    jira_tasks: List[str] = Field(default_factory=list)
    feedback: List[str] = Field(default_factory=list)
    iteration: int = 0
    approvals: Dict[str, bool] = Field(default_factory=dict)
    
    def approved(self) -> bool:
        """Check if both dev and presenter have approved the project."""
        return (
            self.approvals.get("dev", False) and 
            self.approvals.get("presenter", False)
        )
    
    def to_dict(self) -> Dict:
        """Convert state to dictionary for serialization."""
        return self.model_dump()
    
    def json_export(self) -> str:
        """Export state as JSON string."""
        return self.model_dump_json(indent=2)
