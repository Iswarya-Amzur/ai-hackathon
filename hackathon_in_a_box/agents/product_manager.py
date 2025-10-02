"""
Product Manager agent for product vision, roadmap, and requirement definition.

This agent takes research findings and creates a comprehensive product strategy,
including feature prioritization, roadmap planning, and success metrics.
"""

import json
import logging
from typing import Any, Dict

from langchain.schema import HumanMessage, SystemMessage

from .base import BaseAgent
from ..models.state import HackathonState, AgentResult, AgentStatus, ProjectRequirements
from ..config import Config
from ..tools import JiraAdapter

logger = logging.getLogger(__name__)


class ProductManagerAgent(BaseAgent):
    """
    Product Manager agent for product strategy and planning.
    
    Responsibilities:
    - Product vision and strategy
    - Feature prioritization
    - Product roadmap creation
    - Success metrics definition
    - Stakeholder requirement analysis
    - Risk assessment and mitigation
    """
    
    def __init__(self, config: Config):
        """Initialize product manager agent."""
        super().__init__(config, "product_manager")
        self.jira_adapter = JiraAdapter(config.jira)
    
    async def execute(self, state: HackathonState) -> AgentResult:
        """
        Execute product management and planning tasks.
        
        Args:
            state: Current hackathon state
            
        Returns:
            AgentResult with product strategy and planning
        """
        try:
            project_name = state.project_name
            research_data = state.research_data
            
            if not research_data:
                # Create basic product requirements without research data
                product_vision = await self._create_basic_product_vision(project_name, state.requirements)
            else:
                # Create comprehensive product strategy
                product_vision = await self._create_product_vision(project_name, research_data)
            
            # Define features and prioritize
            feature_analysis = await self._analyze_and_prioritize_features(project_name, product_vision, research_data)
            
            # Create product roadmap
            roadmap = await self._create_product_roadmap(project_name, feature_analysis)
            
            # Define success metrics
            success_metrics = await self._define_success_metrics(project_name, product_vision)
            
            # Create risk assessment
            risk_assessment = await self._assess_risks(project_name, product_vision, feature_analysis)
            
            # Generate Jira project structure if available
            jira_structure = self._create_jira_structure(project_name, feature_analysis)
            
            # Update project requirements
            if state.requirements:
                state.requirements.business_objectives = product_vision.get("business_objectives", [])
                state.requirements.key_features = feature_analysis.get("prioritized_features", [])
            else:
                state.requirements = ProjectRequirements(
                    name=project_name,
                    description=product_vision.get("description", ""),
                    business_objectives=product_vision.get("business_objectives", []),
                    key_features=feature_analysis.get("prioritized_features", [])
                )
            
            # Save artifacts
            artifacts = []
            
            # Save product vision document
            vision_doc = self._generate_product_vision_document(product_vision, feature_analysis)
            vision_path = self._save_artifact(vision_doc, "product_vision.md", state)
            artifacts.append(vision_path)
            
            # Save product roadmap
            roadmap_doc = self._generate_roadmap_document(roadmap)
            roadmap_path = self._save_artifact(roadmap_doc, "product_roadmap.md", state)
            artifacts.append(roadmap_path)
            
            # Save success metrics
            metrics_doc = self._generate_metrics_document(success_metrics)
            metrics_path = self._save_artifact(metrics_doc, "success_metrics.md", state)
            artifacts.append(metrics_path)
            
            # Save risk assessment
            risk_doc = self._generate_risk_document(risk_assessment)
            risk_path = self._save_artifact(risk_doc, "risk_assessment.md", state)
            artifacts.append(risk_path)
            
            # Save Jira structure
            if jira_structure:
                jira_doc = self._generate_jira_document(jira_structure)
                jira_path = self._save_artifact(jira_doc, "jira_project_structure.md", state)
                artifacts.append(jira_path)
                
                # Create actual Jira issues if available
                self._create_jira_issues(jira_structure)
            
            return self.create_result(
                status=AgentStatus.COMPLETED,
                output={
                    "product_vision": product_vision,
                    "feature_analysis": feature_analysis,
                    "roadmap": roadmap,
                    "success_metrics": success_metrics,
                    "risk_assessment": risk_assessment,
                    "jira_structure": jira_structure
                },
                artifacts=artifacts
            )
            
        except Exception as e:
            logger.error(f"Product manager agent execution failed: {e}", exc_info=True)
            return self.create_result(
                status=AgentStatus.FAILED,
                errors=[str(e)]
            )
    
    async def _create_product_vision(self, project_name: str, research_data) -> Dict[str, Any]:
        """Create comprehensive product vision based on research."""
        system_prompt = self._create_system_prompt(
            "You are a senior product manager creating a product vision and strategy.",
            f"""
Project: {project_name}

Available Research Data:
- Market Analysis: {research_data.market_analysis if research_data else 'Not available'}
- Market Size: {research_data.market_size if research_data else 'Not available'}
- User Personas: {len(research_data.user_personas) if research_data else 0} personas defined
- Competitors: {len(research_data.competitor_analysis) if research_data else 0} competitors analyzed

Create a comprehensive product vision including:
- Product mission statement
- Value proposition
- Target customer segments
- Business objectives
- Product positioning
- Unique selling points

Respond with valid JSON in this format:
{{
    "mission": "clear mission statement",
    "value_proposition": "compelling value proposition",
    "target_customers": ["segment1", "segment2"],
    "business_objectives": ["objective1", "objective2", "objective3"],
    "positioning": "product positioning statement",
    "unique_selling_points": ["usp1", "usp2", "usp3"],
    "description": "detailed product description"
}}
"""
        )
        
        messages = [
            SystemMessage(content=system_prompt),
            HumanMessage(content=f"Create product vision for {project_name}")
        ]
        
        response = await self.llm.ainvoke(messages)
        return self._extract_json_from_response(response.content)
    
    async def _create_basic_product_vision(self, project_name: str, requirements) -> Dict[str, Any]:
        """Create basic product vision without research data."""
        description = requirements.description if requirements else "No description available"
        
        system_prompt = self._create_system_prompt(
            "You are a product manager creating a product vision based on limited information.",
            f"""
Project: {project_name}
Description: {description}

Create a basic product vision including:
- Product mission statement
- Value proposition
- Business objectives
- Product positioning

Respond with valid JSON in this format:
{{
    "mission": "clear mission statement",
    "value_proposition": "compelling value proposition", 
    "business_objectives": ["objective1", "objective2"],
    "positioning": "product positioning statement",
    "description": "detailed product description"
}}
"""
        )
        
        messages = [
            SystemMessage(content=system_prompt),
            HumanMessage(content=f"Create product vision for {project_name}: {description}")
        ]
        
        response = await self.llm.ainvoke(messages)
        return self._extract_json_from_response(response.content)
    
    async def _analyze_and_prioritize_features(self, project_name: str, product_vision: Dict, research_data) -> Dict[str, Any]:
        """Analyze and prioritize product features."""
        system_prompt = self._create_system_prompt(
            "You are a product manager analyzing and prioritizing features for a hackathon project.",
            f"""
Project: {project_name}
Product Vision: {product_vision.get('description', '')}
Value Proposition: {product_vision.get('value_proposition', '')}

Consider hackathon constraints:
- Limited time (typically 24-48 hours)
- Small team size
- Need for demonstrable MVP
- Focus on core value proposition

Prioritize features using MoSCoW method:
- Must Have: Critical for MVP
- Should Have: Important but not critical
- Could Have: Nice to have if time permits
- Won't Have: Out of scope for hackathon

Respond with valid JSON in this format:
{{
    "core_features": ["feature1", "feature2", "feature3"],
    "must_have": ["feature1", "feature2"],
    "should_have": ["feature3", "feature4"],
    "could_have": ["feature5", "feature6"],
    "wont_have": ["feature7", "feature8"],
    "prioritized_features": ["highest priority first"],
    "mvp_scope": "description of minimum viable product scope",
    "feature_rationale": {{
        "feature1": "why this feature is important",
        "feature2": "why this feature is important"
    }}
}}
"""
        )
        
        messages = [
            SystemMessage(content=system_prompt),
            HumanMessage(content=f"Analyze and prioritize features for {project_name}")
        ]
        
        response = await self.llm.ainvoke(messages)
        return self._extract_json_from_response(response.content)
    
    async def _create_product_roadmap(self, project_name: str, feature_analysis: Dict) -> Dict[str, Any]:
        """Create a product roadmap for the hackathon project."""
        system_prompt = self._create_system_prompt(
            "You are a product manager creating a hackathon roadmap.",
            f"""
Project: {project_name}
Core Features: {feature_analysis.get('core_features', [])}
Must Have Features: {feature_analysis.get('must_have', [])}

Create a time-boxed roadmap for a hackathon with phases:
- Phase 1 (Hours 0-6): Setup and foundation
- Phase 2 (Hours 6-18): Core development 
- Phase 3 (Hours 18-24): Polish and presentation

Respond with valid JSON in this format:
{{
    "phases": [
        {{
            "name": "Phase 1: Foundation",
            "duration": "6 hours",
            "objectives": ["objective1", "objective2"],
            "deliverables": ["deliverable1", "deliverable2"],
            "features": ["feature1", "feature2"]
        }}
    ],
    "milestones": [
        {{
            "name": "milestone name",
            "time": "hour X",
            "criteria": ["success criteria"]
        }}
    ],
    "dependencies": ["dependency1", "dependency2"],
    "risks": ["risk1", "risk2"]
}}
"""
        )
        
        messages = [
            SystemMessage(content=system_prompt),
            HumanMessage(content=f"Create product roadmap for {project_name}")
        ]
        
        response = await self.llm.ainvoke(messages)
        return self._extract_json_from_response(response.content)
    
    async def _define_success_metrics(self, project_name: str, product_vision: Dict) -> Dict[str, Any]:
        """Define success metrics for the project."""
        system_prompt = self._create_system_prompt(
            "You are a product manager defining success metrics.",
            f"""
Project: {project_name}
Business Objectives: {product_vision.get('business_objectives', [])}

Define metrics for:
- Demo success (immediate hackathon goals)
- Product viability (post-hackathon potential)
- User engagement (if applicable)
- Technical performance
- Business impact

Respond with valid JSON in this format:
{{
    "demo_metrics": {{
        "presentation_score": "scoring criteria",
        "demo_completion": "completion criteria",
        "audience_engagement": "engagement measures"
    }},
    "product_metrics": {{
        "user_adoption": "adoption measures",
        "feature_usage": "usage metrics",
        "performance": "performance metrics"
    }},
    "business_metrics": {{
        "value_delivered": "value measures",
        "market_validation": "validation criteria",
        "scalability": "scalability indicators"
    }},
    "kpis": ["kpi1", "kpi2", "kpi3"],
    "success_criteria": ["criteria1", "criteria2"]
}}
"""
        )
        
        messages = [
            SystemMessage(content=system_prompt),
            HumanMessage(content=f"Define success metrics for {project_name}")
        ]
        
        response = await self.llm.ainvoke(messages)
        return self._extract_json_from_response(response.content)
    
    async def _assess_risks(self, project_name: str, product_vision: Dict, feature_analysis: Dict) -> Dict[str, Any]:
        """Assess project risks and mitigation strategies."""
        system_prompt = self._create_system_prompt(
            "You are a product manager conducting risk assessment.",
            f"""
Project: {project_name}
Core Features: {feature_analysis.get('core_features', [])}

Assess risks in categories:
- Technical risks
- Market risks  
- Team/execution risks
- Timeline risks
- Resource risks

For each risk, provide:
- Impact level (High/Medium/Low)
- Probability (High/Medium/Low)
- Mitigation strategy

Respond with valid JSON in this format:
{{
    "risks": [
        {{
            "category": "Technical",
            "description": "risk description",
            "impact": "High/Medium/Low",
            "probability": "High/Medium/Low",
            "mitigation": "mitigation strategy",
            "contingency": "backup plan"
        }}
    ],
    "risk_matrix": {{
        "high_priority": ["risk1", "risk2"],
        "medium_priority": ["risk3", "risk4"],
        "low_priority": ["risk5", "risk6"]
    }},
    "monitoring_plan": "how to monitor and track risks"
}}
"""
        )
        
        messages = [
            SystemMessage(content=system_prompt),
            HumanMessage(content=f"Assess risks for {project_name}")
        ]
        
        response = await self.llm.ainvoke(messages)
        return self._extract_json_from_response(response.content)
    
    def _create_jira_structure(self, project_name: str, feature_analysis: Dict) -> Dict[str, Any]:
        """Create Jira project structure."""
        if not self.jira_adapter.available:
            logger.info("Jira not available - creating structure for documentation only")
        
        # Use Jira adapter to generate project breakdown
        requirements = feature_analysis.get('prioritized_features', [])
        return self.jira_adapter.get_project_breakdown(project_name, requirements)
    
    def _create_jira_issues(self, jira_structure: Dict) -> None:
        """Create actual Jira issues if Jira is available."""
        if not self.jira_adapter.available:
            return
        
        project_key = self.config.jira.project_key
        if not project_key:
            logger.warning("No Jira project key configured")
            return
        
        try:
            # Create epic
            epic_data = jira_structure.get("epic", {})
            epic_key = self.jira_adapter.create_epic(
                project_key,
                epic_data.get("summary", "Hackathon Project"),
                epic_data.get("description", "")
            )
            
            # Create stories
            for story in jira_structure.get("stories", []):
                story_key = self.jira_adapter.create_story(
                    project_key,
                    story.get("summary", ""),
                    story.get("description", ""),
                    epic_key,
                    story.get("story_points")
                )
                
                # Create tasks for this story
                story_tasks = [task for task in jira_structure.get("tasks", []) 
                              if task.get("parent_story") == story.get("summary")]
                
                for task in story_tasks:
                    self.jira_adapter.create_task(
                        project_key,
                        task.get("summary", ""),
                        task.get("description", ""),
                        story_key
                    )
                    
        except Exception as e:
            logger.error(f"Failed to create Jira issues: {e}")
    
    def _generate_product_vision_document(self, product_vision: Dict, feature_analysis: Dict) -> str:
        """Generate product vision document."""
        return f"""# Product Vision Document

## Mission Statement
{product_vision.get('mission', 'Mission statement not defined')}

## Value Proposition
{product_vision.get('value_proposition', 'Value proposition not defined')}

## Product Description
{product_vision.get('description', 'Product description not available')}

## Target Customers
{self._format_list(product_vision.get('target_customers', []))}

## Business Objectives
{self._format_list(product_vision.get('business_objectives', []))}

## Product Positioning
{product_vision.get('positioning', 'Positioning not defined')}

## Unique Selling Points
{self._format_list(product_vision.get('unique_selling_points', []))}

## Core Features
{self._format_list(feature_analysis.get('core_features', []))}

## MVP Scope
{feature_analysis.get('mvp_scope', 'MVP scope not defined')}

---
*Generated by Hackathon in a Box Product Manager Agent*
"""
    
    def _generate_roadmap_document(self, roadmap: Dict) -> str:
        """Generate product roadmap document."""
        content = "# Product Roadmap\n\n"
        
        # Add phases
        for phase in roadmap.get('phases', []):
            content += f"""## {phase.get('name', 'Unnamed Phase')}
**Duration**: {phase.get('duration', 'Not specified')}

### Objectives
{self._format_list(phase.get('objectives', []))}

### Deliverables
{self._format_list(phase.get('deliverables', []))}

### Features
{self._format_list(phase.get('features', []))}

---
"""
        
        # Add milestones
        content += "\n## Milestones\n\n"
        for milestone in roadmap.get('milestones', []):
            content += f"""### {milestone.get('name', 'Unnamed Milestone')}
**Time**: {milestone.get('time', 'Not specified')}

**Success Criteria**:
{self._format_list(milestone.get('criteria', []))}

"""
        
        # Add dependencies and risks
        content += f"""
## Dependencies
{self._format_list(roadmap.get('dependencies', []))}

## Risks
{self._format_list(roadmap.get('risks', []))}

---
*Generated by Hackathon in a Box Product Manager Agent*
"""
        return content
    
    def _generate_metrics_document(self, metrics: Dict) -> str:
        """Generate success metrics document."""
        return f"""# Success Metrics

## Demo Metrics
{self._format_dict(metrics.get('demo_metrics', {}))}

## Product Metrics
{self._format_dict(metrics.get('product_metrics', {}))}

## Business Metrics
{self._format_dict(metrics.get('business_metrics', {}))}

## Key Performance Indicators (KPIs)
{self._format_list(metrics.get('kpis', []))}

## Success Criteria
{self._format_list(metrics.get('success_criteria', []))}

---
*Generated by Hackathon in a Box Product Manager Agent*
"""
    
    def _generate_risk_document(self, risk_assessment: Dict) -> str:
        """Generate risk assessment document."""
        content = "# Risk Assessment\n\n"
        
        # Add risk matrix
        content += "## Risk Priority Matrix\n\n"
        risk_matrix = risk_assessment.get('risk_matrix', {})
        for priority, risks in risk_matrix.items():
            content += f"### {priority.replace('_', ' ').title()}\n"
            content += self._format_list(risks) + "\n\n"
        
        # Add detailed risks
        content += "## Detailed Risk Analysis\n\n"
        for risk in risk_assessment.get('risks', []):
            content += f"""### {risk.get('description', 'Unnamed Risk')}
- **Category**: {risk.get('category', 'Not specified')}
- **Impact**: {risk.get('impact', 'Not assessed')}
- **Probability**: {risk.get('probability', 'Not assessed')}
- **Mitigation**: {risk.get('mitigation', 'No mitigation plan')}
- **Contingency**: {risk.get('contingency', 'No contingency plan')}

"""
        
        content += f"""
## Monitoring Plan
{risk_assessment.get('monitoring_plan', 'No monitoring plan defined')}

---
*Generated by Hackathon in a Box Product Manager Agent*
"""
        return content
    
    def _generate_jira_document(self, jira_structure: Dict) -> str:
        """Generate Jira project structure document."""
        content = "# Jira Project Structure\n\n"
        
        # Epic
        epic = jira_structure.get('epic', {})
        content += f"""## Epic
**Summary**: {epic.get('summary', 'Not defined')}
**Description**: {epic.get('description', 'Not defined')}

"""
        
        # Stories
        content += "## User Stories\n\n"
        for i, story in enumerate(jira_structure.get('stories', []), 1):
            content += f"""### Story {i}: {story.get('summary', 'Unnamed Story')}
- **Description**: {story.get('description', 'Not defined')}
- **Story Points**: {story.get('story_points', 'Not estimated')}

"""
        
        # Tasks
        content += "## Tasks\n\n"
        for i, task in enumerate(jira_structure.get('tasks', []), 1):
            content += f"""### Task {i}: {task.get('summary', 'Unnamed Task')}
- **Description**: {task.get('description', 'Not defined')}
- **Parent Story**: {task.get('parent_story', 'Not linked')}

"""
        
        content += "\n---\n*Generated by Hackathon in a Box Product Manager Agent*"
        return content
    
    def _format_list(self, items: list) -> str:
        """Format a list as markdown bullet points."""
        if not items:
            return "- None specified"
        return '\n'.join(f"- {item}" for item in items)
    
    def _format_dict(self, data: dict) -> str:
        """Format a dictionary as markdown."""
        if not data:
            return "- None specified"
        return '\n'.join(f"- **{key.replace('_', ' ').title()}**: {value}" for key, value in data.items())
