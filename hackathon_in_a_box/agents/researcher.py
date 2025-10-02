"""
Researcher agent for market research and requirement analysis.

This agent conducts market research, analyzes competitors, defines user personas,
and establishes project requirements based on the initial project concept.
"""

import json
import logging
from typing import Any, Dict

from langchain.schema import HumanMessage, SystemMessage

from .base import BaseAgent
from ..models.state import HackathonState, AgentResult, AgentStatus, ResearchData
from ..config import Config

logger = logging.getLogger(__name__)


class ResearcherAgent(BaseAgent):
    """
    Researcher agent for conducting market research and requirement analysis.
    
    Responsibilities:
    - Market analysis and sizing
    - Competitor research
    - User persona development
    - Technical requirement definition
    - Business opportunity assessment
    """
    
    def __init__(self, config: Config):
        """Initialize researcher agent."""
        super().__init__(config, "researcher")
    
    async def execute(self, state: HackathonState) -> AgentResult:
        """
        Execute market research and requirement analysis.
        
        Args:
            state: Current hackathon state
            
        Returns:
            AgentResult with research findings
        """
        try:
            project_name = state.project_name
            project_description = state.requirements.description if state.requirements else "No description provided"
            
            # Conduct market research
            market_research = await self._conduct_market_research(project_name, project_description)
            
            # Analyze competitors
            competitor_analysis = await self._analyze_competitors(project_name, project_description)
            
            # Define user personas
            user_personas = await self._define_user_personas(project_name, project_description)
            
            # Assess market opportunity
            market_opportunity = await self._assess_market_opportunity(project_name, project_description)
            
            # Generate technical requirements
            technical_requirements = await self._generate_technical_requirements(project_name, project_description)
            
            # Create research data object
            research_data = ResearchData(
                market_analysis=market_research.get("analysis", ""),
                competitor_analysis=competitor_analysis.get("competitors", []),
                user_personas=user_personas.get("personas", []),
                market_size=market_opportunity.get("market_size", ""),
                trends=market_opportunity.get("trends", []),
                opportunities=market_opportunity.get("opportunities", [])
            )
            
            # Save artifacts
            artifacts = []
            
            # Save market research report
            market_report = self._generate_market_report(market_research, competitor_analysis, market_opportunity)
            market_report_path = self._save_artifact(market_report, "market_research_report.md", state)
            artifacts.append(market_report_path)
            
            # Save user personas
            personas_content = self._format_user_personas(user_personas.get("personas", []))
            personas_path = self._save_artifact(personas_content, "user_personas.md", state)
            artifacts.append(personas_path)
            
            # Save technical requirements
            tech_req_content = self._format_technical_requirements(technical_requirements)
            tech_req_path = self._save_artifact(tech_req_content, "technical_requirements.md", state)
            artifacts.append(tech_req_path)
            
            # Update state
            state.research_data = research_data
            
            return self.create_result(
                status=AgentStatus.COMPLETED,
                output={
                    "market_research": market_research,
                    "competitor_analysis": competitor_analysis,
                    "user_personas": user_personas,
                    "market_opportunity": market_opportunity,
                    "technical_requirements": technical_requirements
                },
                artifacts=artifacts
            )
            
        except Exception as e:
            logger.error(f"Researcher agent execution failed: {e}", exc_info=True)
            return self.create_result(
                status=AgentStatus.FAILED,
                errors=[str(e)]
            )
    
    async def _conduct_market_research(self, project_name: str, description: str) -> Dict[str, Any]:
        """Conduct market research for the project."""
        system_prompt = self._create_system_prompt(
            "You are a market research specialist conducting comprehensive market analysis.",
            f"""
Project: {project_name}
Description: {description}

Analyze the market for this project. Provide insights on:
- Market size and growth potential
- Current market trends
- Key market drivers
- Market challenges and barriers
- Target market segments
- Geographic considerations

Respond with valid JSON in this format:
{{
    "analysis": "comprehensive market analysis text",
    "market_size": "estimated market size",
    "growth_rate": "projected growth rate",
    "trends": ["trend1", "trend2", "trend3"],
    "challenges": ["challenge1", "challenge2"],
    "segments": ["segment1", "segment2"],
    "geographic_focus": "recommended geographic markets"
}}
"""
        )
        
        messages = [
            SystemMessage(content=system_prompt),
            HumanMessage(content=f"Conduct market research for {project_name}: {description}")
        ]
        
        response = await self.llm.ainvoke(messages)
        return self._extract_json_from_response(response.content)
    
    async def _analyze_competitors(self, project_name: str, description: str) -> Dict[str, Any]:
        """Analyze competitors in the market."""
        system_prompt = self._create_system_prompt(
            "You are a competitive intelligence analyst researching market competitors.",
            f"""
Project: {project_name}
Description: {description}

Identify and analyze potential competitors. For each competitor provide:
- Company/product name
- Brief description
- Strengths and weaknesses
- Market position
- Differentiation opportunities

Respond with valid JSON in this format:
{{
    "competitors": [
        {{
            "name": "Competitor Name",
            "description": "what they do",
            "strengths": ["strength1", "strength2"],
            "weaknesses": ["weakness1", "weakness2"],
            "market_position": "market position description",
            "differentiation_opportunity": "how we can differentiate"
        }}
    ],
    "competitive_landscape": "overall competitive landscape analysis",
    "competitive_advantages": ["our potential advantage 1", "our potential advantage 2"]
}}
"""
        )
        
        messages = [
            SystemMessage(content=system_prompt),
            HumanMessage(content=f"Analyze competitors for {project_name}: {description}")
        ]
        
        response = await self.llm.ainvoke(messages)
        return self._extract_json_from_response(response.content)
    
    async def _define_user_personas(self, project_name: str, description: str) -> Dict[str, Any]:
        """Define user personas for the project."""
        system_prompt = self._create_system_prompt(
            "You are a UX researcher creating detailed user personas.",
            f"""
Project: {project_name}
Description: {description}

Create 2-3 detailed user personas that would be interested in this project. For each persona include:
- Demographics (age, occupation, location)
- Goals and motivations
- Pain points and frustrations
- Technology comfort level
- Preferred communication channels
- Decision-making process

Respond with valid JSON in this format:
{{
    "personas": [
        {{
            "name": "Persona Name",
            "demographics": {{
                "age": "age range",
                "occupation": "job title/industry",
                "location": "geographic location",
                "income": "income range"
            }},
            "goals": ["goal1", "goal2"],
            "pain_points": ["pain1", "pain2"],
            "tech_comfort": "high/medium/low",
            "communication_preferences": ["channel1", "channel2"],
            "decision_factors": ["factor1", "factor2"],
            "quote": "A representative quote from this persona"
        }}
    ]
}}
"""
        )
        
        messages = [
            SystemMessage(content=system_prompt),
            HumanMessage(content=f"Define user personas for {project_name}: {description}")
        ]
        
        response = await self.llm.ainvoke(messages)
        return self._extract_json_from_response(response.content)
    
    async def _assess_market_opportunity(self, project_name: str, description: str) -> Dict[str, Any]:
        """Assess the market opportunity for the project."""
        system_prompt = self._create_system_prompt(
            "You are a business analyst assessing market opportunities.",
            f"""
Project: {project_name}
Description: {description}

Assess the market opportunity including:
- Total Addressable Market (TAM)
- Serviceable Addressable Market (SAM)
- Serviceable Obtainable Market (SOM)
- Market trends and growth drivers
- Timing considerations
- Market readiness

Respond with valid JSON in this format:
{{
    "market_size": "TAM/SAM/SOM estimates",
    "growth_potential": "growth assessment",
    "trends": ["trend1", "trend2", "trend3"],
    "opportunities": ["opportunity1", "opportunity2"],
    "timing": "market timing assessment",
    "readiness": "market readiness level",
    "risk_factors": ["risk1", "risk2"]
}}
"""
        )
        
        messages = [
            SystemMessage(content=system_prompt),
            HumanMessage(content=f"Assess market opportunity for {project_name}: {description}")
        ]
        
        response = await self.llm.ainvoke(messages)
        return self._extract_json_from_response(response.content)
    
    async def _generate_technical_requirements(self, project_name: str, description: str) -> Dict[str, Any]:
        """Generate technical requirements for the project."""
        system_prompt = self._create_system_prompt(
            "You are a technical architect defining system requirements.",
            f"""
Project: {project_name}
Description: {description}

Define technical requirements including:
- Functional requirements
- Non-functional requirements (performance, scalability, security)
- Technology stack recommendations
- Architecture considerations
- Integration requirements
- Deployment requirements

Respond with valid JSON in this format:
{{
    "functional_requirements": ["req1", "req2", "req3"],
    "non_functional_requirements": {{
        "performance": ["perf req1", "perf req2"],
        "scalability": ["scale req1", "scale req2"],
        "security": ["security req1", "security req2"],
        "usability": ["usability req1", "usability req2"]
    }},
    "recommended_tech_stack": {{
        "frontend": ["tech1", "tech2"],
        "backend": ["tech1", "tech2"],
        "database": ["db1", "db2"],
        "infrastructure": ["infra1", "infra2"]
    }},
    "architecture_patterns": ["pattern1", "pattern2"],
    "integrations": ["integration1", "integration2"],
    "deployment_strategy": "deployment approach"
}}
"""
        )
        
        messages = [
            SystemMessage(content=system_prompt),
            HumanMessage(content=f"Generate technical requirements for {project_name}: {description}")
        ]
        
        response = await self.llm.ainvoke(messages)
        return self._extract_json_from_response(response.content)
    
    def _generate_market_report(self, market_research: Dict, competitor_analysis: Dict, market_opportunity: Dict) -> str:
        """Generate a comprehensive market research report."""
        return f"""# Market Research Report

## Executive Summary
{market_research.get('analysis', 'Market analysis not available')}

## Market Size and Opportunity
- **Market Size**: {market_opportunity.get('market_size', 'Not specified')}
- **Growth Potential**: {market_opportunity.get('growth_potential', 'Not assessed')}
- **Market Timing**: {market_opportunity.get('timing', 'Not assessed')}

## Market Trends
{self._format_list(market_opportunity.get('trends', []))}

## Competitive Landscape
{competitor_analysis.get('competitive_landscape', 'Competitive analysis not available')}

### Key Competitors
{self._format_competitors(competitor_analysis.get('competitors', []))}

## Market Opportunities
{self._format_list(market_opportunity.get('opportunities', []))}

## Risk Factors
{self._format_list(market_opportunity.get('risk_factors', []))}

## Recommendations
Based on our research, we recommend:
1. Focus on market segments with the highest growth potential
2. Leverage our competitive advantages to differentiate
3. Address key market challenges proactively
4. Monitor competitive developments closely

---
*Generated by Hackathon in a Box Research Agent*
"""
    
    def _format_competitors(self, competitors: list) -> str:
        """Format competitor information."""
        if not competitors:
            return "No competitors identified"
        
        result = []
        for comp in competitors:
            result.append(f"""
### {comp.get('name', 'Unknown Competitor')}
- **Description**: {comp.get('description', 'Not available')}
- **Strengths**: {', '.join(comp.get('strengths', []))}
- **Weaknesses**: {', '.join(comp.get('weaknesses', []))}
- **Market Position**: {comp.get('market_position', 'Not specified')}
- **Differentiation Opportunity**: {comp.get('differentiation_opportunity', 'Not identified')}
""")
        return '\n'.join(result)
    
    def _format_user_personas(self, personas: list) -> str:
        """Format user personas into markdown."""
        if not personas:
            return "No user personas defined"
        
        content = "# User Personas\n\n"
        
        for persona in personas:
            content += f"""## {persona.get('name', 'Unnamed Persona')}

### Demographics
- **Age**: {persona.get('demographics', {}).get('age', 'Not specified')}
- **Occupation**: {persona.get('demographics', {}).get('occupation', 'Not specified')}
- **Location**: {persona.get('demographics', {}).get('location', 'Not specified')}
- **Income**: {persona.get('demographics', {}).get('income', 'Not specified')}

### Goals
{self._format_list(persona.get('goals', []))}

### Pain Points
{self._format_list(persona.get('pain_points', []))}

### Technology Comfort Level
{persona.get('tech_comfort', 'Not specified')}

### Communication Preferences
{self._format_list(persona.get('communication_preferences', []))}

### Decision Factors
{self._format_list(persona.get('decision_factors', []))}

### Quote
> "{persona.get('quote', 'No quote available')}"

---
"""
        
        return content
    
    def _format_technical_requirements(self, tech_req: Dict) -> str:
        """Format technical requirements into markdown."""
        return f"""# Technical Requirements

## Functional Requirements
{self._format_list(tech_req.get('functional_requirements', []))}

## Non-Functional Requirements

### Performance
{self._format_list(tech_req.get('non_functional_requirements', {}).get('performance', []))}

### Scalability
{self._format_list(tech_req.get('non_functional_requirements', {}).get('scalability', []))}

### Security
{self._format_list(tech_req.get('non_functional_requirements', {}).get('security', []))}

### Usability
{self._format_list(tech_req.get('non_functional_requirements', {}).get('usability', []))}

## Recommended Technology Stack

### Frontend
{self._format_list(tech_req.get('recommended_tech_stack', {}).get('frontend', []))}

### Backend
{self._format_list(tech_req.get('recommended_tech_stack', {}).get('backend', []))}

### Database
{self._format_list(tech_req.get('recommended_tech_stack', {}).get('database', []))}

### Infrastructure
{self._format_list(tech_req.get('recommended_tech_stack', {}).get('infrastructure', []))}

## Architecture Patterns
{self._format_list(tech_req.get('architecture_patterns', []))}

## Required Integrations
{self._format_list(tech_req.get('integrations', []))}

## Deployment Strategy
{tech_req.get('deployment_strategy', 'Not specified')}

---
*Generated by Hackathon in a Box Research Agent*
"""
    
    def _format_list(self, items: list) -> str:
        """Format a list as markdown bullet points."""
        if not items:
            return "- None specified"
        return '\n'.join(f"- {item}" for item in items)
