"""
Main orchestration system for Hackathon in a Box.

This module coordinates the execution of all agents using LangGraph
to create a complete hackathon project from initial idea to final presentation.
"""

import asyncio
import logging
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Optional, Any, TypedDict
from dataclasses import dataclass, field

from langgraph.graph import StateGraph, END

from .config import Config
from .models.state import HackathonState, ProjectPhase, AgentResult
from .agents.researcher import ResearcherAgent
from .agents.product_manager import ProductManagerAgent
from .agents.designer import DesignerAgent
from .agents.developer import DeveloperAgent
from .agents.presenter import PresenterAgent
from .agents.redteam import RedTeamAgent

logger = logging.getLogger(__name__)


class WorkflowState(TypedDict):
    """State for the LangGraph workflow."""
    hackathon_state: HackathonState
    current_phase: ProjectPhase
    agent_results: Dict[str, AgentResult]
    errors: List[str]
    completed_agents: List[str]
    next_agents: List[str]


@dataclass
class ExecutionPlan:
    """Execution plan for the hackathon project."""
    phases: List[ProjectPhase] = field(default_factory=lambda: [
        ProjectPhase.RESEARCH,
        ProjectPhase.PLANNING,
        ProjectPhase.DESIGN,
        ProjectPhase.DEVELOPMENT,
        ProjectPhase.PRESENTATION,
        ProjectPhase.REVIEW
    ])
    agent_dependencies: Dict[str, List[str]] = field(default_factory=lambda: {
        "researcher": [],
        "product_manager": ["researcher"],
        "designer": ["researcher", "product_manager"],
        "developer": ["researcher", "product_manager", "designer"],
        "presenter": ["researcher", "product_manager", "designer", "developer"],
        "redteam": ["researcher", "product_manager", "designer", "developer", "presenter"]
    })
    parallel_execution: Dict[str, List[str]] = field(default_factory=lambda: {
        "phase_1": ["researcher"],
        "phase_2": ["product_manager"],
        "phase_3": ["designer"],
        "phase_4": ["developer"],
        "phase_5": ["presenter"],
        "phase_6": ["redteam"]
    })


class HackathonOrchestrator:
    """Main orchestrator for coordinating all hackathon agents."""
    
    def __init__(self, config: Config):
        """Initialize the orchestrator."""
        self.config = config
        self.agents = {}
        self.execution_plan = ExecutionPlan()
        self.workflow = None
        
        # Initialize agents
        self._initialize_agents()
        
        # Build workflow
        self._build_workflow()
    
    def _initialize_agents(self):
        """Initialize all agents."""
        logger.info("Initializing agents...")
        
        try:
            self.agents = {
                "researcher": ResearcherAgent(self.config),
                "product_manager": ProductManagerAgent(self.config),
                "designer": DesignerAgent(self.config),
                "developer": DeveloperAgent(self.config),
                "presenter": PresenterAgent(self.config),
                "redteam": RedTeamAgent(self.config)
            }
            logger.info(f"Initialized {len(self.agents)} agents successfully")
        except Exception as e:
            logger.error(f"Failed to initialize agents: {e}")
            raise
    
    def _build_workflow(self):
        """Build the LangGraph workflow."""
        logger.info("Building LangGraph workflow...")
        
        # Create workflow graph
        workflow = StateGraph(WorkflowState)
        
        # Add nodes for each agent
        workflow.add_node("researcher", self._execute_researcher)
        workflow.add_node("product_manager", self._execute_product_manager)
        workflow.add_node("designer", self._execute_designer)
        workflow.add_node("developer", self._execute_developer)
        workflow.add_node("presenter", self._execute_presenter)
        workflow.add_node("redteam", self._execute_redteam)
        workflow.add_node("coordinator", self._coordinate_execution)
        workflow.add_node("finalizer", self._finalize_project)
        
        # Define workflow edges based on dependencies
        workflow.set_entry_point("coordinator")
        workflow.add_edge("coordinator", "researcher")
        workflow.add_edge("researcher", "product_manager")
        workflow.add_edge("product_manager", "designer")
        workflow.add_edge("designer", "developer")
        workflow.add_edge("developer", "presenter")
        workflow.add_edge("presenter", "redteam")
        workflow.add_edge("redteam", "finalizer")
        workflow.add_edge("finalizer", END)
        
        # Compile workflow
        self.workflow = workflow.compile()
        logger.info("Workflow built successfully")
    
    async def orchestrate_hackathon(
        self,
        project_idea: str,
        project_name: Optional[str] = None,
        target_audience: Optional[str] = None,
        constraints: Optional[Dict[str, Any]] = None
    ) -> HackathonState:
        """
        Orchestrate the complete hackathon project development.
        
        Args:
            project_idea: The initial project idea or description
            project_name: Optional project name
            target_audience: Optional target audience description
            constraints: Optional constraints (budget, timeline, technology, etc.)
        
        Returns:
            Final hackathon state with all deliverables
        """
        logger.info(f"Starting hackathon orchestration for idea: {project_idea[:100]}...")
        
        # Initialize hackathon state
        initial_state = HackathonState(
            project_idea=project_idea,
            project_name=project_name or self._generate_project_name(project_idea),
            target_audience=target_audience,
            constraints=constraints or {},
            current_phase=ProjectPhase.RESEARCH,
            start_time=datetime.now()
        )
        
        # Initialize workflow state
        workflow_state: WorkflowState = {
            "hackathon_state": initial_state,
            "current_phase": ProjectPhase.RESEARCH,
            "agent_results": {},
            "errors": [],
            "completed_agents": [],
            "next_agents": ["researcher"]
        }
        
        try:
            # Execute workflow
            logger.info("Executing workflow...")
            final_state = await self.workflow.ainvoke(workflow_state)
            
            # Extract final hackathon state
            hackathon_state = final_state["hackathon_state"]
            hackathon_state.end_time = datetime.now()
            hackathon_state.current_phase = ProjectPhase.COMPLETED
            
            # Generate final report
            await self._generate_final_report(hackathon_state, final_state["agent_results"])
            
            logger.info("Hackathon orchestration completed successfully")
            return hackathon_state
            
        except Exception as e:
            logger.error(f"Hackathon orchestration failed: {e}")
            initial_state.errors.append(f"Orchestration failed: {str(e)}")
            initial_state.current_phase = ProjectPhase.FAILED
            initial_state.end_time = datetime.now()
            return initial_state
    
    async def _coordinate_execution(self, state: WorkflowState) -> WorkflowState:
        """Coordinate the execution flow."""
        logger.info("Coordinating execution flow...")
        
        hackathon_state = state["hackathon_state"]
        
        # Log current state
        logger.info(f"Current phase: {hackathon_state.current_phase}")
        logger.info(f"Project: {hackathon_state.project_name}")
        logger.info(f"Completed agents: {state['completed_agents']}")
        
        # Update project output directory
        project_dir = self.config.get_project_output_dir(hackathon_state.project_name)
        hackathon_state.project_directory = str(project_dir)
        
        return state
    
    async def _execute_researcher(self, state: WorkflowState) -> WorkflowState:
        """Execute the researcher agent."""
        logger.info("Executing Researcher Agent...")
        
        try:
            hackathon_state = state["hackathon_state"]
            hackathon_state.current_phase = ProjectPhase.RESEARCH
            
            # Execute researcher
            result = await self.agents["researcher"].execute(hackathon_state)
            
            # Update state
            state["agent_results"]["researcher"] = result
            state["completed_agents"].append("researcher")
            hackathon_state.research_data = result.artifacts
            
            # Update next agents
            state["next_agents"] = ["product_manager"]
            
            logger.info("Researcher Agent completed successfully")
            
        except Exception as e:
            logger.error(f"Researcher Agent failed: {e}")
            state["errors"].append(f"Researcher Agent failed: {str(e)}")
        
        return state
    
    async def _execute_product_manager(self, state: WorkflowState) -> WorkflowState:
        """Execute the product manager agent."""
        logger.info("Executing Product Manager Agent...")
        
        try:
            hackathon_state = state["hackathon_state"]
            hackathon_state.current_phase = ProjectPhase.PLANNING
            
            # Execute product manager
            result = await self.agents["product_manager"].execute(hackathon_state)
            
            # Update state
            state["agent_results"]["product_manager"] = result
            state["completed_agents"].append("product_manager")
            hackathon_state.product_plan = result.artifacts
            
            # Update next agents
            state["next_agents"] = ["designer"]
            
            logger.info("Product Manager Agent completed successfully")
            
        except Exception as e:
            logger.error(f"Product Manager Agent failed: {e}")
            state["errors"].append(f"Product Manager Agent failed: {str(e)}")
        
        return state
    
    async def _execute_designer(self, state: WorkflowState) -> WorkflowState:
        """Execute the designer agent."""
        logger.info("Executing Designer Agent...")
        
        try:
            hackathon_state = state["hackathon_state"]
            hackathon_state.current_phase = ProjectPhase.DESIGN
            
            # Execute designer
            result = await self.agents["designer"].execute(hackathon_state)
            
            # Update state
            state["agent_results"]["designer"] = result
            state["completed_agents"].append("designer")
            hackathon_state.design_assets = result.artifacts
            
            # Update next agents
            state["next_agents"] = ["developer"]
            
            logger.info("Designer Agent completed successfully")
            
        except Exception as e:
            logger.error(f"Designer Agent failed: {e}")
            state["errors"].append(f"Designer Agent failed: {str(e)}")
        
        return state
    
    async def _execute_developer(self, state: WorkflowState) -> WorkflowState:
        """Execute the developer agent."""
        logger.info("Executing Developer Agent...")
        
        try:
            hackathon_state = state["hackathon_state"]
            hackathon_state.current_phase = ProjectPhase.DEVELOPMENT
            
            # Execute developer
            result = await self.agents["developer"].execute(hackathon_state)
            
            # Update state
            state["agent_results"]["developer"] = result
            state["completed_agents"].append("developer")
            hackathon_state.code_artifacts = result.artifacts
            
            # Update next agents
            state["next_agents"] = ["presenter"]
            
            logger.info("Developer Agent completed successfully")
            
        except Exception as e:
            logger.error(f"Developer Agent failed: {e}")
            state["errors"].append(f"Developer Agent failed: {str(e)}")
        
        return state
    
    async def _execute_presenter(self, state: WorkflowState) -> WorkflowState:
        """Execute the presenter agent."""
        logger.info("Executing Presenter Agent...")
        
        try:
            hackathon_state = state["hackathon_state"]
            hackathon_state.current_phase = ProjectPhase.PRESENTATION
            
            # Execute presenter
            result = await self.agents["presenter"].execute(hackathon_state)
            
            # Update state
            state["agent_results"]["presenter"] = result
            state["completed_agents"].append("presenter")
            hackathon_state.presentation_materials = result.artifacts
            
            # Update next agents
            state["next_agents"] = ["redteam"]
            
            logger.info("Presenter Agent completed successfully")
            
        except Exception as e:
            logger.error(f"Presenter Agent failed: {e}")
            state["errors"].append(f"Presenter Agent failed: {str(e)}")
        
        return state
    
    async def _execute_redteam(self, state: WorkflowState) -> WorkflowState:
        """Execute the red team agent."""
        logger.info("Executing Red Team Agent...")
        
        try:
            hackathon_state = state["hackathon_state"]
            hackathon_state.current_phase = ProjectPhase.REVIEW
            
            # Execute red team
            result = await self.agents["redteam"].execute(hackathon_state)
            
            # Update state
            state["agent_results"]["redteam"] = result
            state["completed_agents"].append("redteam")
            hackathon_state.quality_report = result.artifacts
            
            # Update next agents
            state["next_agents"] = ["finalizer"]
            
            logger.info("Red Team Agent completed successfully")
            
        except Exception as e:
            logger.error(f"Red Team Agent failed: {e}")
            state["errors"].append(f"Red Team Agent failed: {str(e)}")
        
        return state
    
    async def _finalize_project(self, state: WorkflowState) -> WorkflowState:
        """Finalize the project and prepare deliverables."""
        logger.info("Finalizing project...")
        
        try:
            hackathon_state = state["hackathon_state"]
            
            # Collect all deliverables
            all_deliverables = []
            for agent_name, result in state["agent_results"].items():
                all_deliverables.extend(result.deliverables)
            
            hackathon_state.final_deliverables = all_deliverables
            
            # Calculate success metrics
            success_rate = len(state["completed_agents"]) / len(self.agents)
            hackathon_state.success_metrics = {
                "agents_completed": len(state["completed_agents"]),
                "total_agents": len(self.agents),
                "success_rate": success_rate,
                "errors_count": len(state["errors"]),
                "deliverables_count": len(all_deliverables),
                "execution_time": (datetime.now() - hackathon_state.start_time).total_seconds()
            }
            
            logger.info(f"Project finalized with {success_rate:.1%} success rate")
            
        except Exception as e:
            logger.error(f"Project finalization failed: {e}")
            state["errors"].append(f"Finalization failed: {str(e)}")
        
        return state
    
    async def _generate_final_report(self, hackathon_state: HackathonState, agent_results: Dict[str, AgentResult]):
        """Generate a comprehensive final report."""
        logger.info("Generating final report...")
        
        try:
            project_dir = Path(hackathon_state.project_directory)
            report_path = project_dir / "FINAL_REPORT.md"
            
            # Generate report content
            report_content = self._create_report_content(hackathon_state, agent_results)
            
            # Save report
            with open(report_path, 'w', encoding='utf-8') as f:
                f.write(report_content)
            
            logger.info(f"Final report saved to {report_path}")
            
        except Exception as e:
            logger.error(f"Failed to generate final report: {e}")
    
    def _create_report_content(self, hackathon_state: HackathonState, agent_results: Dict[str, AgentResult]) -> str:
        """Create the content for the final report."""
        execution_time = hackathon_state.success_metrics.get("execution_time", 0)
        
        report = f"""# Hackathon Project Report: {hackathon_state.project_name}

## Project Overview
- **Project Idea**: {hackathon_state.project_idea}
- **Target Audience**: {hackathon_state.target_audience or "General"}
- **Start Time**: {hackathon_state.start_time.strftime("%Y-%m-%d %H:%M:%S")}
- **End Time**: {hackathon_state.end_time.strftime("%Y-%m-%d %H:%M:%S") if hackathon_state.end_time else "In Progress"}
- **Execution Time**: {execution_time:.1f} seconds

## Success Metrics
- **Agents Completed**: {hackathon_state.success_metrics.get("agents_completed", 0)}/{hackathon_state.success_metrics.get("total_agents", 6)}
- **Success Rate**: {hackathon_state.success_metrics.get("success_rate", 0):.1%}
- **Deliverables Generated**: {hackathon_state.success_metrics.get("deliverables_count", 0)}
- **Errors Encountered**: {hackathon_state.success_metrics.get("errors_count", 0)}

## Agent Execution Summary

"""
        
        # Add agent results
        for agent_name, result in agent_results.items():
            report += f"""### {agent_name.title()} Agent
- **Status**: {"✅ Completed" if result.success else "❌ Failed"}
- **Execution Time**: {result.execution_time:.1f}s
- **Deliverables**: {len(result.deliverables)}
- **Artifacts**: {len(result.artifacts)}

"""
            if result.error:
                report += f"- **Error**: {result.error}\n\n"
        
        # Add deliverables section
        report += "## Final Deliverables\n\n"
        for i, deliverable in enumerate(hackathon_state.final_deliverables, 1):
            report += f"{i}. **{deliverable}**\n"
        
        # Add constraints and considerations
        if hackathon_state.constraints:
            report += "\n## Project Constraints\n\n"
            for key, value in hackathon_state.constraints.items():
                report += f"- **{key.title()}**: {value}\n"
        
        # Add errors if any
        if hackathon_state.errors:
            report += "\n## Errors and Issues\n\n"
            for i, error in enumerate(hackathon_state.errors, 1):
                report += f"{i}. {error}\n"
        
        report += f"""
## Project Structure

The complete project has been generated in: `{hackathon_state.project_directory}`

### Key Directories:
- `research/` - Market research and analysis
- `product/` - Product requirements and roadmap
- `design/` - UI/UX designs and wireframes
- `development/` - Source code and technical documentation
- `presentation/` - Pitch decks and demo materials
- `quality/` - Security and quality assessment reports

## Next Steps

1. Review all generated artifacts in their respective directories
2. Address any security or quality issues highlighted in the Red Team report
3. Refine the MVP based on product roadmap priorities
4. Use the presentation materials for your hackathon pitch
5. Follow the deployment guides in the development section

---

*Generated by Hackathon in a Box - AI-Powered Hackathon Project Generator*
"""
        
        return report
    
    def _generate_project_name(self, project_idea: str) -> str:
        """Generate a project name from the idea."""
        # Simple name generation - could be enhanced with LLM
        words = project_idea.lower().split()[:3]
        name = "_".join(word.strip(".,!?;:") for word in words if word.isalpha())
        return name.title().replace("_", " ")
    
    async def get_execution_status(self) -> Dict[str, Any]:
        """Get current execution status."""
        return {
            "agents_available": list(self.agents.keys()),
            "workflow_ready": self.workflow is not None,
            "config_valid": bool(self.config.llm.api_key),
            "integrations": {
                "github": self.config.is_integration_enabled("github"),
                "jira": self.config.is_integration_enabled("jira"),
                "slack": self.config.is_integration_enabled("slack")
            }
        }
    
    async def validate_dependencies(self) -> Dict[str, bool]:
        """Validate that all dependencies are properly configured."""
        validation_results = {}
        
        # Check LLM configuration
        validation_results["llm_configured"] = bool(self.config.llm.api_key)
        
        # Check agent initialization
        for agent_name, agent in self.agents.items():
            try:
                # Simple validation - could be enhanced
                validation_results[f"{agent_name}_ready"] = agent is not None
            except Exception:
                validation_results[f"{agent_name}_ready"] = False
        
        # Check output directory
        validation_results["output_directory_accessible"] = self.config.output_directory.exists()
        
        return validation_results
