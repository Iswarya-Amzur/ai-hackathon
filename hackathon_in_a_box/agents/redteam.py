"""
Red Team agent for security assessment, quality review, and risk analysis.

This agent conducts security assessments, code quality reviews, business risk analysis,
and provides recommendations for improvements and mitigation strategies.
"""

import json
import logging
from typing import Any, Dict

from langchain.schema import HumanMessage, SystemMessage

from .base import BaseAgent
from ..models.state import HackathonState, AgentResult, AgentStatus, SecurityAssessment
from ..config import Config

logger = logging.getLogger(__name__)


class RedTeamAgent(BaseAgent):
    """
    Red Team agent for security assessment and quality review.
    
    Responsibilities:
    - Security vulnerability assessment
    - Code quality analysis
    - Business risk evaluation
    - Compliance checking
    - Penetration testing planning
    - Risk mitigation recommendations
    """
    
    def __init__(self, config: Config):
        """Initialize red team agent."""
        super().__init__(config, "redteam")
    
    async def execute(self, state: HackathonState) -> AgentResult:
        """
        Execute security assessment and quality review tasks.
        
        Args:
            state: Current hackathon state
            
        Returns:
            AgentResult with security assessment and recommendations
        """
        try:
            project_name = state.project_name
            code_artifacts = state.code_artifacts
            design_specs = state.design_specs
            requirements = state.requirements
            research_data = state.research_data
            
            # Conduct security vulnerability assessment
            security_assessment = await self._conduct_security_assessment(
                project_name, code_artifacts, design_specs
            )
            
            # Perform code quality analysis
            code_quality_analysis = await self._analyze_code_quality(
                project_name, code_artifacts
            )
            
            # Evaluate business risks
            business_risk_analysis = await self._evaluate_business_risks(
                project_name, requirements, research_data
            )
            
            # Check compliance requirements
            compliance_assessment = await self._assess_compliance(
                project_name, security_assessment, requirements
            )
            
            # Create penetration testing plan
            penetration_testing_plan = await self._create_penetration_testing_plan(
                project_name, security_assessment, code_artifacts
            )
            
            # Generate improvement recommendations
            improvement_recommendations = await self._generate_improvement_recommendations(
                security_assessment, code_quality_analysis, business_risk_analysis
            )
            
            # Create risk mitigation strategy
            risk_mitigation_strategy = await self._create_risk_mitigation_strategy(
                project_name, security_assessment, business_risk_analysis
            )
            
            # Save artifacts
            artifacts = []
            
            # Save security assessment report
            security_report = self._generate_security_report(
                security_assessment, code_quality_analysis, compliance_assessment
            )
            security_path = self._save_artifact(security_report, "security_assessment_report.md", state)
            artifacts.append(security_path)
            
            # Save business risk analysis
            risk_report = self._generate_business_risk_report(business_risk_analysis)
            risk_path = self._save_artifact(risk_report, "business_risk_analysis.md", state)
            artifacts.append(risk_path)
            
            # Save penetration testing plan
            pentest_plan = self._generate_penetration_testing_document(penetration_testing_plan)
            pentest_path = self._save_artifact(pentest_plan, "penetration_testing_plan.md", state)
            artifacts.append(pentest_path)
            
            # Save improvement recommendations
            improvements_doc = self._generate_improvements_document(improvement_recommendations)
            improvements_path = self._save_artifact(improvements_doc, "improvement_recommendations.md", state)
            artifacts.append(improvements_path)
            
            # Save risk mitigation strategy
            mitigation_doc = self._generate_mitigation_strategy_document(risk_mitigation_strategy)
            mitigation_path = self._save_artifact(mitigation_doc, "risk_mitigation_strategy.md", state)
            artifacts.append(mitigation_path)
            
            # Save compliance checklist
            compliance_doc = self._generate_compliance_document(compliance_assessment)
            compliance_path = self._save_artifact(compliance_doc, "compliance_checklist.md", state)
            artifacts.append(compliance_path)
            
            # Create security assessment object
            security_assessment_obj = SecurityAssessment(
                vulnerability_scan=security_assessment.get('vulnerabilities', []),
                code_quality_score=code_quality_analysis.get('overall_score', 0.0),
                security_recommendations=improvement_recommendations.get('security_recommendations', []),
                compliance_check=compliance_assessment,
                risk_assessment=risk_mitigation_strategy.get('executive_summary', '')
            )
            
            # Update state
            state.security_assessment = security_assessment_obj
            
            return self.create_result(
                status=AgentStatus.COMPLETED,
                output={
                    "security_assessment": security_assessment,
                    "code_quality_analysis": code_quality_analysis,
                    "business_risk_analysis": business_risk_analysis,
                    "compliance_assessment": compliance_assessment,
                    "penetration_testing_plan": penetration_testing_plan,
                    "improvement_recommendations": improvement_recommendations,
                    "risk_mitigation_strategy": risk_mitigation_strategy
                },
                artifacts=artifacts
            )
            
        except Exception as e:
            logger.error(f"Red team agent execution failed: {e}", exc_info=True)
            return self.create_result(
                status=AgentStatus.FAILED,
                errors=[str(e)]
            )
    
    async def _conduct_security_assessment(
        self, 
        project_name: str, 
        code_artifacts, 
        design_specs
    ) -> Dict[str, Any]:
        """Conduct comprehensive security vulnerability assessment."""
        tech_stack = []
        if code_artifacts:
            # Extract technology information from artifacts
            tech_stack = ["Web Application"]  # Placeholder
        
        system_prompt = self._create_system_prompt(
            "You are a cybersecurity expert conducting a comprehensive security assessment.",
            f"""
Project: {project_name}
Technology Stack: {tech_stack}
Has Code Artifacts: {bool(code_artifacts)}
Has Design Specs: {bool(design_specs)}

Conduct a security assessment covering:
- OWASP Top 10 vulnerabilities
- Authentication and authorization flaws
- Data protection issues
- API security concerns
- Infrastructure security
- Privacy compliance

Respond with valid JSON in this format:
{{
    "security_score": 7.5,
    "vulnerabilities": [
        {{
            "category": "OWASP A01:2021 - Broken Access Control",
            "severity": "High/Medium/Low",
            "description": "detailed vulnerability description",
            "impact": "potential impact if exploited",
            "likelihood": "High/Medium/Low",
            "mitigation": "specific mitigation steps",
            "testing_method": "how to test for this vulnerability"
        }}
    ],
    "authentication_security": {{
        "assessment": "strength of authentication mechanisms",
        "recommendations": ["recommendation1", "recommendation2"],
        "compliance": "meets/fails security standards"
    }},
    "data_protection": {{
        "encryption_status": "assessment of data encryption",
        "data_handling": "how sensitive data is managed",
        "privacy_concerns": ["concern1", "concern2"]
    }},
    "api_security": {{
        "authentication": "API authentication assessment",
        "rate_limiting": "rate limiting implementation",
        "input_validation": "input validation strength",
        "common_vulnerabilities": ["vuln1", "vuln2"]
    }},
    "infrastructure_security": {{
        "deployment_security": "deployment configuration security",
        "network_security": "network security assessment",
        "container_security": "container security if applicable"
    }},
    "security_best_practices": {{
        "implemented": ["practice1", "practice2"],
        "missing": ["missing_practice1", "missing_practice2"],
        "priority_fixes": ["fix1", "fix2"]
    }}
}}
"""
        )
        
        messages = [
            SystemMessage(content=system_prompt),
            HumanMessage(content=f"Conduct security assessment for {project_name}")
        ]
        
        response = await self.llm.ainvoke(messages)
        return self._extract_json_from_response(response.content)
    
    async def _analyze_code_quality(self, project_name: str, code_artifacts) -> Dict[str, Any]:
        """Analyze code quality and technical debt."""
        has_code = bool(code_artifacts and code_artifacts.code_files)
        
        system_prompt = self._create_system_prompt(
            "You are a senior software engineer conducting code quality analysis.",
            f"""
Project: {project_name}
Has Code Implementation: {has_code}

Analyze code quality across multiple dimensions:
- Code structure and organization
- Documentation quality
- Testing coverage
- Performance considerations
- Maintainability
- Technical debt

Respond with valid JSON in this format:
{{
    "overall_score": 8.2,
    "code_structure": {{
        "score": 8.0,
        "assessment": "code organization quality",
        "strengths": ["strength1", "strength2"],
        "weaknesses": ["weakness1", "weakness2"]
    }},
    "documentation": {{
        "score": 7.5,
        "coverage": "percentage or assessment",
        "quality": "documentation quality assessment",
        "missing_areas": ["area1", "area2"]
    }},
    "testing": {{
        "score": 6.0,
        "coverage_estimate": "estimated test coverage",
        "testing_types": ["unit", "integration", "e2e"],
        "missing_tests": ["area1", "area2"],
        "test_quality": "test quality assessment"
    }},
    "performance": {{
        "score": 7.0,
        "potential_bottlenecks": ["bottleneck1", "bottleneck2"],
        "optimization_opportunities": ["opportunity1", "opportunity2"],
        "scalability_concerns": ["concern1", "concern2"]
    }},
    "maintainability": {{
        "score": 8.5,
        "code_complexity": "complexity assessment",
        "refactoring_needs": ["need1", "need2"],
        "dependency_management": "dependency health"
    }},
    "technical_debt": {{
        "debt_level": "High/Medium/Low",
        "debt_areas": ["area1", "area2"],
        "immediate_fixes": ["fix1", "fix2"],
        "long_term_improvements": ["improvement1", "improvement2"]
    }},
    "security_code_review": {{
        "security_practices": ["practice1", "practice2"],
        "security_vulnerabilities": ["vuln1", "vuln2"],
        "secure_coding_compliance": "compliance assessment"
    }}
}}
"""
        )
        
        messages = [
            SystemMessage(content=system_prompt),
            HumanMessage(content=f"Analyze code quality for {project_name}")
        ]
        
        response = await self.llm.ainvoke(messages)
        return self._extract_json_from_response(response.content)
    
    async def _evaluate_business_risks(
        self, 
        project_name: str, 
        requirements, 
        research_data
    ) -> Dict[str, Any]:
        """Evaluate business and operational risks."""
        market_data = ""
        if research_data:
            market_data = f"Market size: {research_data.market_size}, Competitors: {len(research_data.competitor_analysis)}"
        
        business_objectives = []
        if requirements:
            business_objectives = requirements.business_objectives
        
        system_prompt = self._create_system_prompt(
            "You are a business risk analyst evaluating project risks and mitigation strategies.",
            f"""
Project: {project_name}
Market Data: {market_data}
Business Objectives: {business_objectives}

Evaluate business risks across categories:
- Market risks
- Technical risks
- Operational risks
- Financial risks
- Legal and compliance risks
- Competitive risks

Respond with valid JSON in this format:
{{
    "overall_risk_level": "High/Medium/Low",
    "risk_categories": [
        {{
            "category": "Market Risk",
            "risk_level": "High/Medium/Low",
            "risks": [
                {{
                    "risk": "market saturation",
                    "probability": "High/Medium/Low",
                    "impact": "High/Medium/Low", 
                    "description": "detailed risk description",
                    "indicators": ["early warning sign1", "early warning sign2"],
                    "mitigation": "mitigation strategy"
                }}
            ]
        }}
    ],
    "risk_matrix": {{
        "high_priority": ["risk1", "risk2"],
        "medium_priority": ["risk3", "risk4"],
        "low_priority": ["risk5", "risk6"]
    }},
    "business_continuity": {{
        "single_points_of_failure": ["failure point1", "failure point2"],
        "backup_plans": ["backup plan1", "backup plan2"],
        "recovery_strategies": ["strategy1", "strategy2"]
    }},
    "competitive_analysis": {{
        "competitive_threats": ["threat1", "threat2"],
        "market_positioning_risks": ["risk1", "risk2"],
        "differentiation_sustainability": "assessment"
    }},
    "regulatory_compliance": {{
        "applicable_regulations": ["regulation1", "regulation2"],
        "compliance_gaps": ["gap1", "gap2"],
        "compliance_timeline": "timeline for compliance"
    }}
}}
"""
        )
        
        messages = [
            SystemMessage(content=system_prompt),
            HumanMessage(content=f"Evaluate business risks for {project_name}")
        ]
        
        response = await self.llm.ainvoke(messages)
        return self._extract_json_from_response(response.content)
    
    async def _assess_compliance(
        self, 
        project_name: str, 
        security_assessment: Dict, 
        requirements
    ) -> Dict[str, Any]:
        """Assess compliance with relevant standards and regulations."""
        data_handling = security_assessment.get('data_protection', {})
        
        system_prompt = self._create_system_prompt(
            "You are a compliance officer assessing regulatory and standards compliance.",
            f"""
Project: {project_name}
Data Protection Status: {data_handling}
Project Type: Web Application (assumed)

Assess compliance with relevant standards:
- GDPR (if handling EU data)
- CCPA (if handling California residents' data)
- SOC 2 (for service organizations)
- ISO 27001 (information security)
- OWASP standards
- Industry-specific regulations

Respond with valid JSON in this format:
{{
    "compliance_score": 7.0,
    "applicable_standards": [
        {{
            "standard": "GDPR",
            "applicability": "High/Medium/Low/Not Applicable",
            "current_compliance": "Compliant/Partially Compliant/Non-Compliant",
            "requirements": ["requirement1", "requirement2"],
            "gaps": ["gap1", "gap2"],
            "remediation_effort": "High/Medium/Low"
        }}
    ],
    "data_privacy": {{
        "privacy_policy_needed": true,
        "consent_mechanisms": "assessment of consent handling",
        "data_subject_rights": "right to access, delete, etc.",
        "data_retention_policy": "data retention assessment"
    }},
    "security_standards": {{
        "owasp_compliance": "compliance with OWASP guidelines",
        "encryption_standards": "encryption compliance",
        "access_control_standards": "access control compliance"
    }},
    "audit_readiness": {{
        "documentation_completeness": "audit documentation status",
        "audit_trail": "logging and monitoring capabilities",
        "compliance_monitoring": "ongoing compliance monitoring"
    }},
    "remediation_plan": [
        {{
            "compliance_area": "GDPR data handling",
            "priority": "High/Medium/Low",
            "effort_required": "hours or complexity",
            "deadline": "recommended completion date",
            "steps": ["step1", "step2"]
        }}
    ]
}}
"""
        )
        
        messages = [
            SystemMessage(content=system_prompt),
            HumanMessage(content=f"Assess compliance requirements for {project_name}")
        ]
        
        response = await self.llm.ainvoke(messages)
        return self._extract_json_from_response(response.content)
    
    async def _create_penetration_testing_plan(
        self, 
        project_name: str, 
        security_assessment: Dict, 
        code_artifacts
    ) -> Dict[str, Any]:
        """Create comprehensive penetration testing plan."""
        vulnerabilities = security_assessment.get('vulnerabilities', [])
        
        system_prompt = self._create_system_prompt(
            "You are a penetration testing specialist creating a comprehensive testing plan.",
            f"""
Project: {project_name}
Identified Vulnerabilities: {len(vulnerabilities)} vulnerabilities found
Has Code Access: {bool(code_artifacts)}

Create a penetration testing plan including:
- Testing methodology
- Test scenarios
- Tools and techniques
- Timeline and phases
- Reporting requirements

Respond with valid JSON in this format:
{{
    "testing_methodology": "OWASP Testing Guide / NIST / Custom",
    "testing_phases": [
        {{
            "phase": "Reconnaissance",
            "duration": "1-2 hours",
            "objectives": ["objective1", "objective2"],
            "techniques": ["technique1", "technique2"],
            "tools": ["tool1", "tool2"],
            "expected_outcomes": ["outcome1", "outcome2"]
        }}
    ],
    "test_scenarios": [
        {{
            "scenario": "Authentication Bypass",
            "priority": "High/Medium/Low",
            "test_cases": ["test case1", "test case2"],
            "success_criteria": "what constitutes successful exploitation",
            "impact_assessment": "potential impact if successful"
        }}
    ],
    "automated_testing": {{
        "tools": ["OWASP ZAP", "Burp Suite", "Nmap"],
        "scan_types": ["vulnerability scan", "port scan", "web app scan"],
        "automation_scripts": ["script1", "script2"]
    }},
    "manual_testing": {{
        "focus_areas": ["authentication", "authorization", "input validation"],
        "testing_techniques": ["technique1", "technique2"],
        "time_allocation": "hours per area"
    }},
    "testing_environment": {{
        "setup_requirements": ["requirement1", "requirement2"],
        "test_data_needs": ["test data type1", "test data type2"],
        "isolation_requirements": "testing environment isolation needs"
    }},
    "reporting_requirements": {{
        "report_format": "format specifications",
        "severity_classification": "how to classify findings",
        "remediation_timeline": "recommended fix timelines",
        "stakeholder_communication": "who needs what information"
    }}
}}
"""
        )
        
        messages = [
            SystemMessage(content=system_prompt),
            HumanMessage(content=f"Create penetration testing plan for {project_name}")
        ]
        
        response = await self.llm.ainvoke(messages)
        return self._extract_json_from_response(response.content)
    
    async def _generate_improvement_recommendations(
        self, 
        security_assessment: Dict, 
        code_quality_analysis: Dict, 
        business_risk_analysis: Dict
    ) -> Dict[str, Any]:
        """Generate comprehensive improvement recommendations."""
        security_score = security_assessment.get('security_score', 0)
        code_score = code_quality_analysis.get('overall_score', 0)
        business_risk = business_risk_analysis.get('overall_risk_level', 'Medium')
        
        system_prompt = self._create_system_prompt(
            "You are a senior consultant providing improvement recommendations across security, code quality, and business risk areas.",
            f"""
Security Score: {security_score}/10
Code Quality Score: {code_score}/10
Business Risk Level: {business_risk}

Generate prioritized recommendations for:
- Security improvements
- Code quality enhancements
- Business risk mitigation
- Process improvements
- Long-term strategic recommendations

Respond with valid JSON in this format:
{{
    "priority_matrix": {{
        "critical": ["critical item1", "critical item2"],
        "high": ["high priority item1", "high priority item2"],
        "medium": ["medium priority item1", "medium priority item2"],
        "low": ["low priority item1", "low priority item2"]
    }},
    "security_recommendations": [
        {{
            "recommendation": "implement multi-factor authentication",
            "priority": "Critical/High/Medium/Low",
            "effort": "hours or complexity level",
            "impact": "security impact description",
            "implementation_steps": ["step1", "step2", "step3"],
            "timeline": "recommended timeline",
            "dependencies": ["dependency1", "dependency2"]
        }}
    ],
    "code_quality_recommendations": [
        {{
            "recommendation": "add comprehensive unit tests",
            "priority": "High/Medium/Low",
            "effort": "development effort required",
            "impact": "quality impact description", 
            "implementation_approach": "how to implement",
            "success_metrics": ["metric1", "metric2"]
        }}
    ],
    "business_recommendations": [
        {{
            "recommendation": "develop business continuity plan",
            "priority": "High/Medium/Low",
            "business_impact": "impact on business operations",
            "implementation_plan": "step-by-step implementation",
            "resource_requirements": ["resource1", "resource2"],
            "timeline": "implementation timeline"
        }}
    ],
    "process_improvements": [
        {{
            "process": "development workflow",
            "current_state": "current process description",
            "recommended_state": "improved process description",
            "benefits": ["benefit1", "benefit2"],
            "implementation_challenges": ["challenge1", "challenge2"]
        }}
    ],
    "strategic_recommendations": {{
        "short_term": ["3-6 month recommendations"],
        "medium_term": ["6-12 month recommendations"],
        "long_term": ["1+ year recommendations"],
        "investment_priorities": ["priority1", "priority2"]
    }}
}}
"""
        )
        
        messages = [
            SystemMessage(content=system_prompt),
            HumanMessage(content="Generate comprehensive improvement recommendations")
        ]
        
        response = await self.llm.ainvoke(messages)
        return self._extract_json_from_response(response.content)
    
    async def _create_risk_mitigation_strategy(
        self, 
        project_name: str, 
        security_assessment: Dict, 
        business_risk_analysis: Dict
    ) -> Dict[str, Any]:
        """Create comprehensive risk mitigation strategy."""
        system_prompt = self._create_system_prompt(
            "You are a risk management specialist creating a comprehensive risk mitigation strategy.",
            f"""
Project: {project_name}
Security Assessment: {security_assessment.get('security_score', 0)}/10
Business Risk Level: {business_risk_analysis.get('overall_risk_level', 'Medium')}

Create a risk mitigation strategy including:
- Risk prioritization
- Mitigation plans for each risk category
- Monitoring and early warning systems
- Incident response procedures
- Business continuity planning

Respond with valid JSON in this format:
{{
    "executive_summary": "high-level risk overview and strategy",
    "risk_appetite": "organization's risk tolerance level",
    "mitigation_strategies": [
        {{
            "risk_category": "Security Risks",
            "mitigation_approach": "defense in depth",
            "specific_controls": ["control1", "control2"],
            "monitoring_metrics": ["metric1", "metric2"],
            "escalation_triggers": ["trigger1", "trigger2"],
            "review_frequency": "monthly/quarterly"
        }}
    ],
    "incident_response": {{
        "response_team": "roles and responsibilities",
        "escalation_procedures": "when and how to escalate",
        "communication_plan": "stakeholder notification process",
        "recovery_procedures": "how to recover from incidents",
        "lessons_learned_process": "post-incident review process"
    }},
    "business_continuity": {{
        "critical_processes": ["process1", "process2"],
        "backup_procedures": ["backup1", "backup2"],
        "recovery_time_objectives": "RTO for different scenarios",
        "recovery_point_objectives": "RPO for data recovery",
        "alternate_operations": "how to operate during disruptions"
    }},
    "monitoring_framework": {{
        "key_risk_indicators": ["kri1", "kri2"],
        "monitoring_frequency": "real-time/daily/weekly",
        "reporting_structure": "who gets what reports when",
        "threshold_settings": "when to trigger alerts",
        "dashboard_requirements": "risk monitoring dashboard needs"
    }},
    "governance": {{
        "risk_ownership": "who owns which risks",
        "review_processes": "regular risk review procedures",
        "decision_frameworks": "how risk decisions are made",
        "documentation_requirements": "what needs to be documented",
        "training_needs": "risk management training requirements"
    }}
}}
"""
        )
        
        messages = [
            SystemMessage(content=system_prompt),
            HumanMessage(content=f"Create risk mitigation strategy for {project_name}")
        ]
        
        response = await self.llm.ainvoke(messages)
        return self._extract_json_from_response(response.content)
    
    def _generate_security_report(
        self, 
        security_assessment: Dict, 
        code_quality_analysis: Dict, 
        compliance_assessment: Dict
    ) -> str:
        """Generate comprehensive security assessment report."""
        return f"""# Security Assessment Report

## Executive Summary
**Overall Security Score**: {security_assessment.get('security_score', 0)}/10
**Code Quality Score**: {code_quality_analysis.get('overall_score', 0)}/10
**Compliance Score**: {compliance_assessment.get('compliance_score', 0)}/10

## Security Vulnerabilities

### High Severity Vulnerabilities
{self._format_vulnerabilities(security_assessment.get('vulnerabilities', []), 'High')}

### Medium Severity Vulnerabilities
{self._format_vulnerabilities(security_assessment.get('vulnerabilities', []), 'Medium')}

### Low Severity Vulnerabilities
{self._format_vulnerabilities(security_assessment.get('vulnerabilities', []), 'Low')}

## Authentication & Authorization
{self._format_auth_assessment(security_assessment.get('authentication_security', {}))}

## Data Protection
{self._format_data_protection(security_assessment.get('data_protection', {}))}

## API Security
{self._format_api_security(security_assessment.get('api_security', {}))}

## Infrastructure Security
{self._format_infrastructure_security(security_assessment.get('infrastructure_security', {}))}

## Code Quality Analysis
{self._format_code_quality_summary(code_quality_analysis)}

## Compliance Assessment
{self._format_compliance_summary(compliance_assessment)}

## Security Best Practices
### Implemented
{self._format_list(security_assessment.get('security_best_practices', {}).get('implemented', []))}

### Missing
{self._format_list(security_assessment.get('security_best_practices', {}).get('missing', []))}

### Priority Fixes
{self._format_list(security_assessment.get('security_best_practices', {}).get('priority_fixes', []))}

## Recommendations
Based on this assessment, we recommend immediate attention to high and medium severity vulnerabilities, 
implementation of missing security best practices, and establishment of regular security review processes.

---
*Generated by Hackathon in a Box Red Team Agent*
"""
    
    def _generate_business_risk_report(self, business_risk_analysis: Dict) -> str:
        """Generate business risk analysis report."""
        content = f"""# Business Risk Analysis Report

## Executive Summary
**Overall Risk Level**: {business_risk_analysis.get('overall_risk_level', 'Not assessed')}

## Risk Categories Analysis

"""
        
        for category in business_risk_analysis.get('risk_categories', []):
            content += f"""### {category.get('category', 'Unknown Category')}
**Risk Level**: {category.get('risk_level', 'Not assessed')}

"""
            for risk in category.get('risks', []):
                content += f"""#### {risk.get('risk', 'Unnamed Risk')}
- **Probability**: {risk.get('probability', 'Not assessed')}
- **Impact**: {risk.get('impact', 'Not assessed')}
- **Description**: {risk.get('description', 'No description')}
- **Early Warning Indicators**: {', '.join(risk.get('indicators', []))}
- **Mitigation Strategy**: {risk.get('mitigation', 'No mitigation defined')}

"""
        
        content += f"""
## Risk Priority Matrix
{self._format_risk_matrix(business_risk_analysis.get('risk_matrix', {}))}

## Business Continuity Assessment
{self._format_business_continuity(business_risk_analysis.get('business_continuity', {}))}

## Competitive Analysis
{self._format_competitive_analysis(business_risk_analysis.get('competitive_analysis', {}))}

## Regulatory Compliance
{self._format_regulatory_compliance(business_risk_analysis.get('regulatory_compliance', {}))}

---
*Generated by Hackathon in a Box Red Team Agent*
"""
        return content
    
    def _generate_penetration_testing_document(self, pentest_plan: Dict) -> str:
        """Generate penetration testing plan document."""
        content = f"""# Penetration Testing Plan

## Testing Methodology
{pentest_plan.get('testing_methodology', 'Not specified')}

## Testing Phases

"""
        
        for phase in pentest_plan.get('testing_phases', []):
            content += f"""### {phase.get('phase', 'Unnamed Phase')}
**Duration**: {phase.get('duration', 'Not specified')}

**Objectives**:
{self._format_list(phase.get('objectives', []))}

**Techniques**:
{self._format_list(phase.get('techniques', []))}

**Tools**:
{self._format_list(phase.get('tools', []))}

**Expected Outcomes**:
{self._format_list(phase.get('expected_outcomes', []))}

---
"""
        
        content += f"""
## Test Scenarios

"""
        
        for scenario in pentest_plan.get('test_scenarios', []):
            content += f"""### {scenario.get('scenario', 'Unnamed Scenario')}
**Priority**: {scenario.get('priority', 'Not specified')}

**Test Cases**:
{self._format_list(scenario.get('test_cases', []))}

**Success Criteria**: {scenario.get('success_criteria', 'Not defined')}
**Impact Assessment**: {scenario.get('impact_assessment', 'Not assessed')}

---
"""
        
        content += f"""
## Automated Testing
{self._format_automated_testing(pentest_plan.get('automated_testing', {}))}

## Manual Testing
{self._format_manual_testing(pentest_plan.get('manual_testing', {}))}

## Testing Environment
{self._format_testing_environment(pentest_plan.get('testing_environment', {}))}

## Reporting Requirements
{self._format_reporting_requirements(pentest_plan.get('reporting_requirements', {}))}

---
*Generated by Hackathon in a Box Red Team Agent*
"""
        return content
    
    def _generate_improvements_document(self, improvements: Dict) -> str:
        """Generate improvement recommendations document."""
        content = "# Improvement Recommendations\n\n"
        
        # Priority matrix
        content += "## Priority Matrix\n\n"
        matrix = improvements.get('priority_matrix', {})
        for priority, items in matrix.items():
            content += f"### {priority.title()} Priority\n"
            content += self._format_list(items) + "\n\n"
        
        # Security recommendations
        content += "## Security Recommendations\n\n"
        for rec in improvements.get('security_recommendations', []):
            content += f"""### {rec.get('recommendation', 'Unnamed Recommendation')}
**Priority**: {rec.get('priority', 'Not specified')}
**Effort**: {rec.get('effort', 'Not estimated')}
**Impact**: {rec.get('impact', 'Not specified')}

**Implementation Steps**:
{self._format_list(rec.get('implementation_steps', []))}

**Timeline**: {rec.get('timeline', 'Not specified')}
**Dependencies**: {', '.join(rec.get('dependencies', []))}

---
"""
        
        # Code quality recommendations
        content += "## Code Quality Recommendations\n\n"
        for rec in improvements.get('code_quality_recommendations', []):
            content += f"""### {rec.get('recommendation', 'Unnamed Recommendation')}
**Priority**: {rec.get('priority', 'Not specified')}
**Effort**: {rec.get('effort', 'Not estimated')}
**Impact**: {rec.get('impact', 'Not specified')}

**Implementation Approach**: {rec.get('implementation_approach', 'Not defined')}
**Success Metrics**: {', '.join(rec.get('success_metrics', []))}

---
"""
        
        # Business recommendations
        content += "## Business Recommendations\n\n"
        for rec in improvements.get('business_recommendations', []):
            content += f"""### {rec.get('recommendation', 'Unnamed Recommendation')}
**Priority**: {rec.get('priority', 'Not specified')}
**Business Impact**: {rec.get('business_impact', 'Not specified')}

**Implementation Plan**: {rec.get('implementation_plan', 'Not defined')}
**Resource Requirements**: {', '.join(rec.get('resource_requirements', []))}
**Timeline**: {rec.get('timeline', 'Not specified')}

---
"""
        
        # Strategic recommendations
        strategic = improvements.get('strategic_recommendations', {})
        content += f"""
## Strategic Recommendations

### Short-term (3-6 months)
{self._format_list(strategic.get('short_term', []))}

### Medium-term (6-12 months)
{self._format_list(strategic.get('medium_term', []))}

### Long-term (1+ years)
{self._format_list(strategic.get('long_term', []))}

### Investment Priorities
{self._format_list(strategic.get('investment_priorities', []))}

---
*Generated by Hackathon in a Box Red Team Agent*
"""
        return content
    
    def _generate_mitigation_strategy_document(self, strategy: Dict) -> str:
        """Generate risk mitigation strategy document."""
        content = f"""# Risk Mitigation Strategy

## Executive Summary
{strategy.get('executive_summary', 'Executive summary not provided')}

## Risk Appetite
{strategy.get('risk_appetite', 'Risk appetite not defined')}

## Mitigation Strategies

"""
        
        for mitigation in strategy.get('mitigation_strategies', []):
            content += f"""### {mitigation.get('risk_category', 'Unknown Risk Category')}
**Approach**: {mitigation.get('mitigation_approach', 'Not defined')}

**Specific Controls**:
{self._format_list(mitigation.get('specific_controls', []))}

**Monitoring Metrics**:
{self._format_list(mitigation.get('monitoring_metrics', []))}

**Escalation Triggers**:
{self._format_list(mitigation.get('escalation_triggers', []))}

**Review Frequency**: {mitigation.get('review_frequency', 'Not specified')}

---
"""
        
        content += f"""
## Incident Response
{self._format_incident_response(strategy.get('incident_response', {}))}

## Business Continuity
{self._format_business_continuity_strategy(strategy.get('business_continuity', {}))}

## Monitoring Framework
{self._format_monitoring_framework(strategy.get('monitoring_framework', {}))}

## Governance
{self._format_governance(strategy.get('governance', {}))}

---
*Generated by Hackathon in a Box Red Team Agent*
"""
        return content
    
    def _generate_compliance_document(self, compliance: Dict) -> str:
        """Generate compliance checklist document."""
        content = f"""# Compliance Checklist

## Overall Compliance Score
{compliance.get('compliance_score', 0)}/10

## Applicable Standards

"""
        
        for standard in compliance.get('applicable_standards', []):
            content += f"""### {standard.get('standard', 'Unknown Standard')}
**Applicability**: {standard.get('applicability', 'Not assessed')}
**Current Compliance**: {standard.get('current_compliance', 'Not assessed')}
**Remediation Effort**: {standard.get('remediation_effort', 'Not estimated')}

**Requirements**:
{self._format_list(standard.get('requirements', []))}

**Gaps**:
{self._format_list(standard.get('gaps', []))}

---
"""
        
        content += f"""
## Data Privacy
{self._format_data_privacy(compliance.get('data_privacy', {}))}

## Security Standards
{self._format_security_standards(compliance.get('security_standards', {}))}

## Audit Readiness
{self._format_audit_readiness(compliance.get('audit_readiness', {}))}

## Remediation Plan

"""
        
        for item in compliance.get('remediation_plan', []):
            content += f"""### {item.get('compliance_area', 'Unknown Area')}
**Priority**: {item.get('priority', 'Not specified')}
**Effort Required**: {item.get('effort_required', 'Not estimated')}
**Deadline**: {item.get('deadline', 'Not specified')}

**Steps**:
{self._format_list(item.get('steps', []))}

---
"""
        
        content += "\n---\n*Generated by Hackathon in a Box Red Team Agent*"
        return content
    
    # Helper formatting methods
    def _format_vulnerabilities(self, vulnerabilities: list, severity: str) -> str:
        """Format vulnerabilities by severity."""
        filtered_vulns = [v for v in vulnerabilities if v.get('severity') == severity]
        if not filtered_vulns:
            return f"No {severity.lower()} severity vulnerabilities identified."
        
        content = ""
        for vuln in filtered_vulns:
            content += f"""
#### {vuln.get('category', 'Unknown Category')}
**Description**: {vuln.get('description', 'No description')}
**Impact**: {vuln.get('impact', 'Not specified')}
**Likelihood**: {vuln.get('likelihood', 'Not assessed')}
**Mitigation**: {vuln.get('mitigation', 'No mitigation provided')}
**Testing Method**: {vuln.get('testing_method', 'Not specified')}
"""
        return content
    
    def _format_auth_assessment(self, auth: Dict) -> str:
        """Format authentication assessment."""
        if not auth:
            return "Authentication assessment not available"
        
        return f"""
**Assessment**: {auth.get('assessment', 'Not provided')}
**Compliance**: {auth.get('compliance', 'Not assessed')}

**Recommendations**:
{self._format_list(auth.get('recommendations', []))}
"""
    
    def _format_data_protection(self, data_protection: Dict) -> str:
        """Format data protection assessment."""
        if not data_protection:
            return "Data protection assessment not available"
        
        return f"""
**Encryption Status**: {data_protection.get('encryption_status', 'Not assessed')}
**Data Handling**: {data_protection.get('data_handling', 'Not assessed')}

**Privacy Concerns**:
{self._format_list(data_protection.get('privacy_concerns', []))}
"""
    
    def _format_api_security(self, api_security: Dict) -> str:
        """Format API security assessment."""
        if not api_security:
            return "API security assessment not available"
        
        return f"""
**Authentication**: {api_security.get('authentication', 'Not assessed')}
**Rate Limiting**: {api_security.get('rate_limiting', 'Not assessed')}
**Input Validation**: {api_security.get('input_validation', 'Not assessed')}

**Common Vulnerabilities**:
{self._format_list(api_security.get('common_vulnerabilities', []))}
"""
    
    def _format_infrastructure_security(self, infra_security: Dict) -> str:
        """Format infrastructure security assessment."""
        if not infra_security:
            return "Infrastructure security assessment not available"
        
        return f"""
**Deployment Security**: {infra_security.get('deployment_security', 'Not assessed')}
**Network Security**: {infra_security.get('network_security', 'Not assessed')}
**Container Security**: {infra_security.get('container_security', 'Not assessed')}
"""
    
    def _format_code_quality_summary(self, code_quality: Dict) -> str:
        """Format code quality summary."""
        if not code_quality:
            return "Code quality analysis not available"
        
        return f"""
**Overall Score**: {code_quality.get('overall_score', 0)}/10

**Structure Score**: {code_quality.get('code_structure', {}).get('score', 0)}/10
**Documentation Score**: {code_quality.get('documentation', {}).get('score', 0)}/10
**Testing Score**: {code_quality.get('testing', {}).get('score', 0)}/10
**Performance Score**: {code_quality.get('performance', {}).get('score', 0)}/10
**Maintainability Score**: {code_quality.get('maintainability', {}).get('score', 0)}/10

**Technical Debt Level**: {code_quality.get('technical_debt', {}).get('debt_level', 'Not assessed')}
"""
    
    def _format_compliance_summary(self, compliance: Dict) -> str:
        """Format compliance summary."""
        if not compliance:
            return "Compliance assessment not available"
        
        return f"""
**Compliance Score**: {compliance.get('compliance_score', 0)}/10
**Standards Assessed**: {len(compliance.get('applicable_standards', []))}
**Privacy Policy Needed**: {compliance.get('data_privacy', {}).get('privacy_policy_needed', 'Not assessed')}
"""
    
    def _format_risk_matrix(self, risk_matrix: Dict) -> str:
        """Format risk priority matrix."""
        content = ""
        for priority, risks in risk_matrix.items():
            content += f"\n### {priority.replace('_', ' ').title()}\n"
            content += self._format_list(risks) + "\n"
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
        content = ""
        for key, value in data.items():
            if isinstance(value, list):
                content += f"- **{key.replace('_', ' ').title()}**: {', '.join(value)}\n"
            else:
                content += f"- **{key.replace('_', ' ').title()}**: {value}\n"
        return content
    
    # Additional formatting methods for complex sections
    def _format_business_continuity(self, bc: Dict) -> str:
        """Format business continuity section."""
        if not bc:
            return "Business continuity assessment not available"
        
        return f"""
**Single Points of Failure**: {', '.join(bc.get('single_points_of_failure', []))}
**Backup Plans**: {', '.join(bc.get('backup_plans', []))}
**Recovery Strategies**: {', '.join(bc.get('recovery_strategies', []))}
"""
    
    def _format_competitive_analysis(self, comp: Dict) -> str:
        """Format competitive analysis section."""
        if not comp:
            return "Competitive analysis not available"
        
        return f"""
**Competitive Threats**: {', '.join(comp.get('competitive_threats', []))}
**Market Positioning Risks**: {', '.join(comp.get('market_positioning_risks', []))}
**Differentiation Sustainability**: {comp.get('differentiation_sustainability', 'Not assessed')}
"""
    
    def _format_regulatory_compliance(self, reg: Dict) -> str:
        """Format regulatory compliance section."""
        if not reg:
            return "Regulatory compliance assessment not available"
        
        return f"""
**Applicable Regulations**: {', '.join(reg.get('applicable_regulations', []))}
**Compliance Gaps**: {', '.join(reg.get('compliance_gaps', []))}
**Compliance Timeline**: {reg.get('compliance_timeline', 'Not specified')}
"""
    
    def _format_automated_testing(self, auto_test: Dict) -> str:
        """Format automated testing section."""
        if not auto_test:
            return "Automated testing plan not available"
        
        return f"""
**Tools**: {', '.join(auto_test.get('tools', []))}
**Scan Types**: {', '.join(auto_test.get('scan_types', []))}
**Automation Scripts**: {', '.join(auto_test.get('automation_scripts', []))}
"""
    
    def _format_manual_testing(self, manual_test: Dict) -> str:
        """Format manual testing section."""
        if not manual_test:
            return "Manual testing plan not available"
        
        return f"""
**Focus Areas**: {', '.join(manual_test.get('focus_areas', []))}
**Testing Techniques**: {', '.join(manual_test.get('testing_techniques', []))}
**Time Allocation**: {manual_test.get('time_allocation', 'Not specified')}
"""
    
    def _format_testing_environment(self, test_env: Dict) -> str:
        """Format testing environment section."""
        if not test_env:
            return "Testing environment requirements not available"
        
        return f"""
**Setup Requirements**: {', '.join(test_env.get('setup_requirements', []))}
**Test Data Needs**: {', '.join(test_env.get('test_data_needs', []))}
**Isolation Requirements**: {test_env.get('isolation_requirements', 'Not specified')}
"""
    
    def _format_reporting_requirements(self, reporting: Dict) -> str:
        """Format reporting requirements section."""
        if not reporting:
            return "Reporting requirements not available"
        
        return f"""
**Report Format**: {reporting.get('report_format', 'Not specified')}
**Severity Classification**: {reporting.get('severity_classification', 'Not specified')}
**Remediation Timeline**: {reporting.get('remediation_timeline', 'Not specified')}
**Stakeholder Communication**: {reporting.get('stakeholder_communication', 'Not specified')}
"""
    
    def _format_incident_response(self, incident: Dict) -> str:
        """Format incident response section."""
        if not incident:
            return "Incident response plan not available"
        
        return f"""
**Response Team**: {incident.get('response_team', 'Not defined')}
**Escalation Procedures**: {incident.get('escalation_procedures', 'Not defined')}
**Communication Plan**: {incident.get('communication_plan', 'Not defined')}
**Recovery Procedures**: {incident.get('recovery_procedures', 'Not defined')}
**Lessons Learned Process**: {incident.get('lessons_learned_process', 'Not defined')}
"""
    
    def _format_business_continuity_strategy(self, bc: Dict) -> str:
        """Format business continuity strategy section."""
        if not bc:
            return "Business continuity strategy not available"
        
        return f"""
**Critical Processes**: {', '.join(bc.get('critical_processes', []))}
**Backup Procedures**: {', '.join(bc.get('backup_procedures', []))}
**Recovery Time Objectives**: {bc.get('recovery_time_objectives', 'Not defined')}
**Recovery Point Objectives**: {bc.get('recovery_point_objectives', 'Not defined')}
**Alternate Operations**: {bc.get('alternate_operations', 'Not defined')}
"""
    
    def _format_monitoring_framework(self, monitoring: Dict) -> str:
        """Format monitoring framework section."""
        if not monitoring:
            return "Monitoring framework not available"
        
        return f"""
**Key Risk Indicators**: {', '.join(monitoring.get('key_risk_indicators', []))}
**Monitoring Frequency**: {monitoring.get('monitoring_frequency', 'Not specified')}
**Reporting Structure**: {monitoring.get('reporting_structure', 'Not defined')}
**Threshold Settings**: {monitoring.get('threshold_settings', 'Not defined')}
**Dashboard Requirements**: {monitoring.get('dashboard_requirements', 'Not defined')}
"""
    
    def _format_governance(self, governance: Dict) -> str:
        """Format governance section."""
        if not governance:
            return "Governance framework not available"
        
        return f"""
**Risk Ownership**: {governance.get('risk_ownership', 'Not defined')}
**Review Processes**: {governance.get('review_processes', 'Not defined')}
**Decision Frameworks**: {governance.get('decision_frameworks', 'Not defined')}
**Documentation Requirements**: {governance.get('documentation_requirements', 'Not defined')}
**Training Needs**: {governance.get('training_needs', 'Not defined')}
"""
    
    def _format_data_privacy(self, privacy: Dict) -> str:
        """Format data privacy section."""
        if not privacy:
            return "Data privacy assessment not available"
        
        return f"""
**Privacy Policy Needed**: {privacy.get('privacy_policy_needed', 'Not assessed')}
**Consent Mechanisms**: {privacy.get('consent_mechanisms', 'Not assessed')}
**Data Subject Rights**: {privacy.get('data_subject_rights', 'Not assessed')}
**Data Retention Policy**: {privacy.get('data_retention_policy', 'Not assessed')}
"""
    
    def _format_security_standards(self, standards: Dict) -> str:
        """Format security standards section."""
        if not standards:
            return "Security standards assessment not available"
        
        return f"""
**OWASP Compliance**: {standards.get('owasp_compliance', 'Not assessed')}
**Encryption Standards**: {standards.get('encryption_standards', 'Not assessed')}
**Access Control Standards**: {standards.get('access_control_standards', 'Not assessed')}
"""
    
    def _format_audit_readiness(self, audit: Dict) -> str:
        """Format audit readiness section."""
        if not audit:
            return "Audit readiness assessment not available"
        
        return f"""
**Documentation Completeness**: {audit.get('documentation_completeness', 'Not assessed')}
**Audit Trail**: {audit.get('audit_trail', 'Not assessed')}
**Compliance Monitoring**: {audit.get('compliance_monitoring', 'Not assessed')}
"""
