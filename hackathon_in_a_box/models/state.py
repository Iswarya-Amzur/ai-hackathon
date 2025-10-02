"""
Pydantic models for state management in the hackathon orchestration system.
"""

from datetime import datetime
from enum import Enum
from typing import Any, Dict, List, Optional
from pydantic import BaseModel, Field


class AgentStatus(str, Enum):
    """Status of an agent in the workflow."""
    PENDING = "pending"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    FAILED = "failed"
    SKIPPED = "skipped"


class WorkflowStage(str, Enum):
    """Stages in the hackathon workflow."""
    RESEARCH = "research"
    PLANNING = "planning"
    DESIGN = "design"
    DEVELOPMENT = "development"
    PRESENTATION = "presentation"
    SECURITY_REVIEW = "security_review"
    COMPLETED = "completed"


class AgentResult(BaseModel):
    """Result from an agent execution."""
    agent_name: str
    status: AgentStatus
    output: Optional[Dict[str, Any]] = None
    artifacts: List[str] = Field(default_factory=list)
    errors: List[str] = Field(default_factory=list)
    execution_time: Optional[float] = None
    timestamp: datetime = Field(default_factory=datetime.now)


class ProjectRequirements(BaseModel):
    """Project requirements and specifications."""
    name: str
    description: str
    target_audience: Optional[str] = None
    key_features: List[str] = Field(default_factory=list)
    technical_constraints: List[str] = Field(default_factory=list)
    business_objectives: List[str] = Field(default_factory=list)


class ResearchData(BaseModel):
    """Market research and analysis data."""
    market_analysis: Optional[str] = None
    competitor_analysis: List[Dict[str, Any]] = Field(default_factory=list)
    user_personas: List[Dict[str, Any]] = Field(default_factory=list)
    market_size: Optional[str] = None
    trends: List[str] = Field(default_factory=list)
    opportunities: List[str] = Field(default_factory=list)


class DesignSpecs(BaseModel):
    """Design specifications and assets."""
    wireframes: List[str] = Field(default_factory=list)
    mockups: List[str] = Field(default_factory=list)
    user_flow: Optional[str] = None
    design_system: Optional[Dict[str, Any]] = None
    accessibility_notes: List[str] = Field(default_factory=list)


class CodeArtifacts(BaseModel):
    """Development artifacts and code."""
    repository_url: Optional[str] = None
    architecture_diagram: Optional[str] = None
    api_documentation: Optional[str] = None
    deployment_instructions: Optional[str] = None
    test_coverage: Optional[float] = None
    code_files: List[str] = Field(default_factory=list)


class PresentationMaterials(BaseModel):
    """Presentation and demo materials."""
    slides_path: Optional[str] = None
    demo_video: Optional[str] = None
    pitch_deck: Optional[str] = None
    executive_summary: Optional[str] = None
    demo_instructions: Optional[str] = None


class SecurityAssessment(BaseModel):
    """Security and quality assessment results."""
    vulnerability_scan: List[Dict[str, Any]] = Field(default_factory=list)
    code_quality_score: Optional[float] = None
    security_recommendations: List[str] = Field(default_factory=list)
    compliance_check: Optional[Dict[str, Any]] = None
    risk_assessment: Optional[str] = None


class HackathonState(BaseModel):
    """
    Main state object for the hackathon workflow.
    
    This class maintains the complete state of a hackathon project,
    including agent results, artifacts, and workflow progress.
    """
    
    # Project metadata
    project_id: str
    project_name: str
    created_at: datetime = Field(default_factory=datetime.now)
    updated_at: datetime = Field(default_factory=datetime.now)
    
    # Workflow state
    current_stage: WorkflowStage = WorkflowStage.RESEARCH
    stages_completed: List[WorkflowStage] = Field(default_factory=list)
    
    # Project definition
    requirements: Optional[ProjectRequirements] = None
    
    # Agent results
    agent_results: Dict[str, AgentResult] = Field(default_factory=dict)
    
    # Artifacts by agent
    research_data: Optional[ResearchData] = None
    design_specs: Optional[DesignSpecs] = None
    code_artifacts: Optional[CodeArtifacts] = None
    presentation_materials: Optional[PresentationMaterials] = None
    security_assessment: Optional[SecurityAssessment] = None
    
    # Workflow metadata
    output_directory: str
    errors: List[str] = Field(default_factory=list)
    warnings: List[str] = Field(default_factory=list)
    
    # Configuration
    model_name: str = "gpt-4o-mini"
    max_iterations: int = 5
    
    class Config:
        """Pydantic configuration."""
        use_enum_values = True
        validate_assignment = True
    
    def update_agent_result(self, agent_name: str, result: AgentResult) -> None:
        """Update the result for a specific agent."""
        self.agent_results[agent_name] = result
        self.updated_at = datetime.now()
    
    def add_error(self, error: str) -> None:
        """Add an error to the state."""
        self.errors.append(error)
        self.updated_at = datetime.now()
    
    def add_warning(self, warning: str) -> None:
        """Add a warning to the state."""
        self.warnings.append(warning)
        self.updated_at = datetime.now()
    
    def advance_stage(self, stage: WorkflowStage) -> None:
        """Advance to the next workflow stage."""
        if self.current_stage not in self.stages_completed:
            self.stages_completed.append(self.current_stage)
        self.current_stage = stage
        self.updated_at = datetime.now()
    
    def is_stage_completed(self, stage: WorkflowStage) -> bool:
        """Check if a stage has been completed."""
        return stage in self.stages_completed
    
    def get_agent_status(self, agent_name: str) -> AgentStatus:
        """Get the status of a specific agent."""
        if agent_name in self.agent_results:
            return self.agent_results[agent_name].status
        return AgentStatus.PENDING
    
    def is_workflow_complete(self) -> bool:
        """Check if the entire workflow is complete."""
        return self.current_stage == WorkflowStage.COMPLETED
    
    def get_completion_percentage(self) -> float:
        """Calculate workflow completion percentage."""
        total_stages = len(WorkflowStage) - 1  # Exclude COMPLETED
        completed_stages = len(self.stages_completed)
        return (completed_stages / total_stages) * 100 if total_stages > 0 else 0
