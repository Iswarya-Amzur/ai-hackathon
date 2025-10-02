"""
Presenter agent for creating presentation materials and demo content.

This agent creates pitch decks, demo scripts, presentation slides, and other
materials needed for presenting the hackathon project.
"""

import json
import logging
from typing import Any, Dict

from langchain.schema import HumanMessage, SystemMessage

from .base import BaseAgent
from ..models.state import HackathonState, AgentResult, AgentStatus, PresentationMaterials
from ..config import Config
from ..tools import DocsAdapter

logger = logging.getLogger(__name__)


class PresenterAgent(BaseAgent):
    """
    Presenter agent for creating presentation materials and demo content.
    
    Responsibilities:
    - Pitch deck creation
    - Demo script writing
    - Presentation slide design
    - Executive summary creation
    - Demo video planning
    - Investor presentation materials
    """
    
    def __init__(self, config: Config):
        """Initialize presenter agent."""
        super().__init__(config, "presenter")
        self.docs_adapter = DocsAdapter()
    
    async def execute(self, state: HackathonState) -> AgentResult:
        """
        Execute presentation creation tasks.
        
        Args:
            state: Current hackathon state
            
        Returns:
            AgentResult with presentation materials
        """
        try:
            project_name = state.project_name
            research_data = state.research_data
            requirements = state.requirements
            design_specs = state.design_specs
            code_artifacts = state.code_artifacts
            
            # Create pitch content
            pitch_content = await self._create_pitch_content(
                project_name, research_data, requirements, code_artifacts
            )
            
            # Generate demo script
            demo_script = await self._create_demo_script(
                project_name, pitch_content, requirements
            )
            
            # Create presentation outline
            presentation_outline = await self._create_presentation_outline(
                project_name, pitch_content, demo_script
            )
            
            # Generate executive summary
            executive_summary = await self._create_executive_summary(
                project_name, pitch_content, research_data
            )
            
            # Create demo video plan
            demo_video_plan = await self._create_demo_video_plan(
                project_name, demo_script, code_artifacts
            )
            
            # Generate marketing materials
            marketing_materials = await self._create_marketing_materials(
                project_name, pitch_content, design_specs
            )
            
            # Save artifacts
            artifacts = []
            
            # Save pitch deck using docs adapter
            pitch_deck_path = None
            if self.docs_adapter.available:
                project_output_dir = self.config.get_project_output_dir(project_name)
                presenter_dir = project_output_dir / "presenter"
                presenter_dir.mkdir(exist_ok=True)
                
                pitch_deck_path = self.docs_adapter.create_pitch_deck(
                    project_name,
                    pitch_content,
                    presenter_dir / "pitch_deck.pptx"
                )
                if pitch_deck_path:
                    artifacts.append(pitch_deck_path)
            
            # Save executive summary using docs adapter
            executive_summary_path = None
            if self.docs_adapter.available:
                project_output_dir = self.config.get_project_output_dir(project_name)
                presenter_dir = project_output_dir / "presenter"
                
                executive_summary_path = self.docs_adapter.create_executive_summary(
                    project_name,
                    {
                        "description": pitch_content.get("problem_statement", ""),
                        "problem_statement": pitch_content.get("problem_statement", ""),
                        "solution_description": pitch_content.get("solution_overview", ""),
                        "target_market": research_data.market_analysis if research_data else "Not available",
                        "tech_stack": code_artifacts.architecture_diagram if code_artifacts else [],
                        "key_features": requirements.key_features if requirements else [],
                        "business_model_description": pitch_content.get("business_model", ""),
                        "timeline": demo_script.get("timeline", []),
                        "success_metrics": pitch_content.get("success_metrics", []),
                        "next_steps": pitch_content.get("next_steps", []),
                        "generated_date": "2024-01-01"  # Will be set to current date
                    },
                    presenter_dir / "executive_summary.md"
                )
                if executive_summary_path:
                    artifacts.append(executive_summary_path)
            
            # Save demo script using docs adapter
            demo_script_path = None
            if self.docs_adapter.available:
                project_output_dir = self.config.get_project_output_dir(project_name)
                presenter_dir = project_output_dir / "presenter"
                
                features = requirements.key_features if requirements else []
                demo_script_path = self.docs_adapter.create_demo_script(
                    project_name,
                    features,
                    presenter_dir / "demo_script.md"
                )
                if demo_script_path:
                    artifacts.append(demo_script_path)
            
            # Save presentation outline
            outline_doc = self._generate_presentation_outline_document(presentation_outline)
            outline_path = self._save_artifact(outline_doc, "presentation_outline.md", state)
            artifacts.append(outline_path)
            
            # Save demo video plan
            video_plan_doc = self._generate_demo_video_document(demo_video_plan)
            video_plan_path = self._save_artifact(video_plan_doc, "demo_video_plan.md", state)
            artifacts.append(video_plan_path)
            
            # Save marketing materials
            marketing_doc = self._generate_marketing_document(marketing_materials)
            marketing_path = self._save_artifact(marketing_doc, "marketing_materials.md", state)
            artifacts.append(marketing_path)
            
            # Save speaker notes
            speaker_notes = self._generate_speaker_notes(pitch_content, demo_script)
            notes_path = self._save_artifact(speaker_notes, "speaker_notes.md", state)
            artifacts.append(notes_path)
            
            # Save Q&A preparation
            qa_prep = self._generate_qa_preparation(pitch_content, research_data, code_artifacts)
            qa_path = self._save_artifact(qa_prep, "qa_preparation.md", state)
            artifacts.append(qa_path)
            
            # Create presentation materials object
            presentation_materials = PresentationMaterials(
                slides_path=pitch_deck_path,
                demo_video=video_plan_path,
                pitch_deck=pitch_deck_path,
                executive_summary=executive_summary_path,
                demo_instructions=demo_script_path
            )
            
            # Update state
            state.presentation_materials = presentation_materials
            
            return self.create_result(
                status=AgentStatus.COMPLETED,
                output={
                    "pitch_content": pitch_content,
                    "demo_script": demo_script,
                    "presentation_outline": presentation_outline,
                    "executive_summary": executive_summary,
                    "demo_video_plan": demo_video_plan,
                    "marketing_materials": marketing_materials
                },
                artifacts=artifacts
            )
            
        except Exception as e:
            logger.error(f"Presenter agent execution failed: {e}", exc_info=True)
            return self.create_result(
                status=AgentStatus.FAILED,
                errors=[str(e)]
            )
    
    async def _create_pitch_content(
        self, 
        project_name: str, 
        research_data, 
        requirements, 
        code_artifacts
    ) -> Dict[str, Any]:
        """Create comprehensive pitch content."""
        market_info = ""
        if research_data:
            market_info = f"Market size: {research_data.market_size}, Trends: {research_data.trends}"
        
        features = []
        if requirements:
            features = requirements.key_features
        
        system_prompt = self._create_system_prompt(
            "You are a presentation specialist creating compelling pitch content for a hackathon project.",
            f"""
Project: {project_name}
Market Information: {market_info}
Key Features: {features}

Create compelling pitch content including:
- Problem statement that resonates
- Solution overview that excites
- Market opportunity that convinces
- Business model that makes sense
- Competitive advantages
- Success metrics and milestones

Make it suitable for a 5-10 minute hackathon presentation.

Respond with valid JSON in this format:
{{
    "tagline": "memorable one-liner for the project",
    "problem_statement": "clear, compelling problem description",
    "solution_overview": "exciting solution description",
    "value_proposition": "unique value we provide",
    "target_audience": "who we serve",
    "market_opportunity": {{
        "size": "market size information",
        "growth": "market growth potential",
        "timing": "why now is the right time"
    }},
    "competitive_advantages": ["advantage1", "advantage2", "advantage3"],
    "business_model": "how we make money",
    "success_metrics": ["metric1", "metric2", "metric3"],
    "demo_highlights": ["feature1", "feature2", "feature3"],
    "next_steps": ["step1", "step2", "step3"],
    "call_to_action": "what we want from the audience"
}}
"""
        )
        
        messages = [
            SystemMessage(content=system_prompt),
            HumanMessage(content=f"Create pitch content for {project_name}")
        ]
        
        response = await self.llm.ainvoke(messages)
        return self._extract_json_from_response(response.content)
    
    async def _create_demo_script(
        self, 
        project_name: str, 
        pitch_content: Dict, 
        requirements
    ) -> Dict[str, Any]:
        """Create detailed demo script."""
        demo_highlights = pitch_content.get("demo_highlights", [])
        features = requirements.key_features if requirements else []
        
        system_prompt = self._create_system_prompt(
            "You are a demo specialist creating an engaging product demonstration script.",
            f"""
Project: {project_name}
Demo Highlights: {demo_highlights}
Key Features: {features}

Create a detailed demo script for a 3-5 minute live demonstration including:
- Demo flow and timing
- Key features to showcase
- User scenarios to demonstrate
- Talking points for each section
- Backup plans if technology fails
- Audience engagement techniques

Respond with valid JSON in this format:
{{
    "demo_duration": "3-5 minutes",
    "demo_flow": [
        {{
            "section": "Introduction",
            "duration": "30 seconds",
            "talking_points": ["point1", "point2"],
            "actions": ["action1", "action2"],
            "key_message": "main message for this section"
        }}
    ],
    "user_scenarios": [
        {{
            "persona": "user type",
            "scenario": "use case description",
            "demo_steps": ["step1", "step2", "step3"],
            "expected_outcome": "what should happen"
        }}
    ],
    "key_features_showcase": [
        {{
            "feature": "feature name",
            "demo_approach": "how to show it",
            "value_highlight": "why it matters",
            "time_allocation": "30 seconds"
        }}
    ],
    "engagement_techniques": ["technique1", "technique2"],
    "backup_plans": ["plan1", "plan2"],
    "closing_statement": "memorable closing line"
}}
"""
        )
        
        messages = [
            SystemMessage(content=system_prompt),
            HumanMessage(content=f"Create demo script for {project_name}")
        ]
        
        response = await self.llm.ainvoke(messages)
        return self._extract_json_from_response(response.content)
    
    async def _create_presentation_outline(
        self, 
        project_name: str, 
        pitch_content: Dict, 
        demo_script: Dict
    ) -> Dict[str, Any]:
        """Create comprehensive presentation outline."""
        system_prompt = self._create_system_prompt(
            "You are a presentation designer creating a structured presentation outline.",
            f"""
Project: {project_name}
Pitch Content: {pitch_content.get('tagline', '')}
Demo Duration: {demo_script.get('demo_duration', '3-5 minutes')}

Create a presentation outline for a 8-10 minute hackathon presentation including:
- Slide structure and timing
- Content for each slide
- Visual design suggestions
- Transition strategies
- Presenter notes

Respond with valid JSON in this format:
{{
    "total_duration": "8-10 minutes",
    "slide_structure": [
        {{
            "slide_number": 1,
            "title": "Title Slide",
            "duration": "30 seconds",
            "content": ["project name", "tagline", "team"],
            "design_notes": "clean, impactful title slide",
            "presenter_notes": ["introduce team", "set the stage"]
        }}
    ],
    "visual_theme": {{
        "color_scheme": "modern colors that reflect the product",
        "font_style": "clean, readable fonts",
        "imagery_style": "screenshots, diagrams, minimal icons"
    }},
    "transition_strategy": "smooth transitions that maintain flow",
    "key_messages": ["message1", "message2", "message3"],
    "backup_slides": ["additional market data", "technical architecture"]
}}
"""
        )
        
        messages = [
            SystemMessage(content=system_prompt),
            HumanMessage(content=f"Create presentation outline for {project_name}")
        ]
        
        response = await self.llm.ainvoke(messages)
        return self._extract_json_from_response(response.content)
    
    async def _create_executive_summary(
        self, 
        project_name: str, 
        pitch_content: Dict, 
        research_data
    ) -> Dict[str, Any]:
        """Create executive summary content."""
        system_prompt = self._create_system_prompt(
            "You are a business writer creating an executive summary for investors and stakeholders.",
            f"""
Project: {project_name}
Problem: {pitch_content.get('problem_statement', '')}
Solution: {pitch_content.get('solution_overview', '')}
Market: {pitch_content.get('market_opportunity', {})}

Create a comprehensive executive summary including:
- Business overview
- Market analysis
- Competitive positioning
- Financial projections
- Risk assessment
- Team credentials

Respond with valid JSON in this format:
{{
    "business_overview": "concise business description",
    "market_analysis": {{
        "target_market": "primary market description",
        "market_size": "size and growth projections", 
        "customer_segments": ["segment1", "segment2"]
    }},
    "competitive_positioning": {{
        "competitive_landscape": "competitor overview",
        "differentiation": "our unique advantages",
        "barriers_to_entry": "what protects our position"
    }},
    "financial_projections": {{
        "revenue_model": "how we make money",
        "cost_structure": "main cost drivers",
        "profitability_timeline": "path to profitability"
    }},
    "risk_assessment": {{
        "technical_risks": ["risk1", "risk2"],
        "market_risks": ["risk1", "risk2"],
        "mitigation_strategies": ["strategy1", "strategy2"]
    }},
    "team_credentials": "team background and expertise",
    "funding_needs": "investment requirements and use of funds"
}}
"""
        )
        
        messages = [
            SystemMessage(content=system_prompt),
            HumanMessage(content=f"Create executive summary for {project_name}")
        ]
        
        response = await self.llm.ainvoke(messages)
        return self._extract_json_from_response(response.content)
    
    async def _create_demo_video_plan(
        self, 
        project_name: str, 
        demo_script: Dict, 
        code_artifacts
    ) -> Dict[str, Any]:
        """Create demo video production plan."""
        system_prompt = self._create_system_prompt(
            "You are a video production specialist creating a demo video plan.",
            f"""
Project: {project_name}
Demo Script: {demo_script.get('demo_duration', '3-5 minutes')}
Available Code: {bool(code_artifacts)}

Create a demo video production plan including:
- Video structure and scenes
- Screen recording requirements
- Voiceover script
- Visual effects and graphics
- Post-production editing plan

Respond with valid JSON in this format:
{{
    "video_duration": "3-5 minutes",
    "video_structure": [
        {{
            "scene": "Introduction",
            "duration": "30 seconds",
            "visual_type": "title screen/talking head",
            "voiceover": "script for this section",
            "screen_recording": false
        }}
    ],
    "recording_requirements": {{
        "screen_resolution": "1920x1080",
        "frame_rate": "30fps",
        "audio_quality": "clear voiceover",
        "recording_tools": ["OBS Studio", "Loom", "screen recorder"]
    }},
    "voiceover_script": "complete narration script",
    "visual_elements": [
        {{
            "type": "title card",
            "content": "project name and tagline",
            "timing": "0-5 seconds"
        }}
    ],
    "post_production": {{
        "editing_software": "DaVinci Resolve/Premiere",
        "effects_needed": ["transitions", "callouts", "zoom effects"],
        "music": "background music suggestions",
        "export_settings": "MP4, 1080p, web-optimized"
    }},
    "backup_options": ["static screenshots with voiceover", "live demo recording"]
}}
"""
        )
        
        messages = [
            SystemMessage(content=system_prompt),
            HumanMessage(content=f"Create demo video plan for {project_name}")
        ]
        
        response = await self.llm.ainvoke(messages)
        return self._extract_json_from_response(response.content)
    
    async def _create_marketing_materials(
        self, 
        project_name: str, 
        pitch_content: Dict, 
        design_specs
    ) -> Dict[str, Any]:
        """Create marketing and promotional materials."""
        tagline = pitch_content.get("tagline", project_name)
        value_prop = pitch_content.get("value_proposition", "")
        
        system_prompt = self._create_system_prompt(
            "You are a marketing specialist creating promotional materials for a product launch.",
            f"""
Project: {project_name}
Tagline: {tagline}
Value Proposition: {value_prop}

Create marketing materials including:
- Social media content
- Press release template
- Product description
- Feature highlights
- Marketing copy

Respond with valid JSON in this format:
{{
    "social_media": {{
        "twitter_post": "compelling 280-character tweet",
        "linkedin_post": "professional LinkedIn announcement",
        "instagram_caption": "visual-friendly Instagram caption",
        "hashtags": ["#hashtag1", "#hashtag2", "#hashtag3"]
    }},
    "press_release": {{
        "headline": "attention-grabbing headline",
        "lead_paragraph": "who, what, when, where, why",
        "key_quotes": ["quote from founder", "quote from user"],
        "contact_information": "media contact details"
    }},
    "product_descriptions": {{
        "elevator_pitch": "30-second description",
        "detailed_description": "comprehensive product overview",
        "feature_list": ["key feature 1", "key feature 2", "key feature 3"]
    }},
    "marketing_copy": {{
        "website_hero": "main website heading",
        "call_to_action": "action-oriented button text",
        "value_statements": ["benefit 1", "benefit 2", "benefit 3"]
    }},
    "target_messaging": {{
        "primary_audience": "main target audience messaging",
        "secondary_audience": "secondary target audience messaging",
        "pain_point_messaging": "how we solve their problems"
    }}
}}
"""
        )
        
        messages = [
            SystemMessage(content=system_prompt),
            HumanMessage(content=f"Create marketing materials for {project_name}")
        ]
        
        response = await self.llm.ainvoke(messages)
        return self._extract_json_from_response(response.content)
    
    def _generate_presentation_outline_document(self, outline: Dict) -> str:
        """Generate presentation outline document."""
        content = f"""# Presentation Outline

## Overview
**Total Duration**: {outline.get('total_duration', 'Not specified')}
**Theme**: {outline.get('visual_theme', {}).get('color_scheme', 'Not specified')}

## Slide Structure

"""
        
        for slide in outline.get('slide_structure', []):
            content += f"""### Slide {slide.get('slide_number', '?')}: {slide.get('title', 'Untitled')}
**Duration**: {slide.get('duration', 'Not specified')}

**Content**:
{self._format_list(slide.get('content', []))}

**Design Notes**: {slide.get('design_notes', 'None')}

**Presenter Notes**:
{self._format_list(slide.get('presenter_notes', []))}

---
"""
        
        content += f"""
## Visual Theme
{self._format_visual_theme(outline.get('visual_theme', {}))}

## Transition Strategy
{outline.get('transition_strategy', 'Not specified')}

## Key Messages
{self._format_list(outline.get('key_messages', []))}

## Backup Slides
{self._format_list(outline.get('backup_slides', []))}

---
*Generated by Hackathon in a Box Presenter Agent*
"""
        return content
    
    def _generate_demo_video_document(self, video_plan: Dict) -> str:
        """Generate demo video plan document."""
        content = f"""# Demo Video Production Plan

## Overview
**Duration**: {video_plan.get('video_duration', 'Not specified')}

## Video Structure

"""
        
        for scene in video_plan.get('video_structure', []):
            content += f"""### {scene.get('scene', 'Unnamed Scene')}
**Duration**: {scene.get('duration', 'Not specified')}
**Visual Type**: {scene.get('visual_type', 'Not specified')}
**Screen Recording**: {scene.get('screen_recording', False)}

**Voiceover**:
{scene.get('voiceover', 'No voiceover specified')}

---
"""
        
        content += f"""
## Recording Requirements
{self._format_dict(video_plan.get('recording_requirements', {}))}

## Complete Voiceover Script
{video_plan.get('voiceover_script', 'No script provided')}

## Visual Elements
"""
        
        for element in video_plan.get('visual_elements', []):
            content += f"""
### {element.get('type', 'Unknown Element').title()}
**Content**: {element.get('content', 'Not specified')}
**Timing**: {element.get('timing', 'Not specified')}
"""
        
        content += f"""
## Post-Production Plan
{self._format_dict(video_plan.get('post_production', {}))}

## Backup Options
{self._format_list(video_plan.get('backup_options', []))}

---
*Generated by Hackathon in a Box Presenter Agent*
"""
        return content
    
    def _generate_marketing_document(self, marketing: Dict) -> str:
        """Generate marketing materials document."""
        content = "# Marketing Materials\n\n"
        
        # Social media
        social = marketing.get('social_media', {})
        content += """## Social Media Content

### Twitter
```
""" + social.get('twitter_post', 'No Twitter post created') + """
```

### LinkedIn
```
""" + social.get('linkedin_post', 'No LinkedIn post created') + """
```

### Instagram
```
""" + social.get('instagram_caption', 'No Instagram caption created') + """
```

### Hashtags
""" + ', '.join(social.get('hashtags', [])) + """

"""
        
        # Press release
        press = marketing.get('press_release', {})
        content += f"""## Press Release

### Headline
{press.get('headline', 'No headline provided')}

### Lead Paragraph
{press.get('lead_paragraph', 'No lead paragraph provided')}

### Key Quotes
{self._format_list(press.get('key_quotes', []))}

### Contact Information
{press.get('contact_information', 'No contact information provided')}

"""
        
        # Product descriptions
        product = marketing.get('product_descriptions', {})
        content += f"""## Product Descriptions

### Elevator Pitch (30 seconds)
{product.get('elevator_pitch', 'No elevator pitch provided')}

### Detailed Description
{product.get('detailed_description', 'No detailed description provided')}

### Key Features
{self._format_list(product.get('feature_list', []))}

"""
        
        # Marketing copy
        copy = marketing.get('marketing_copy', {})
        content += f"""## Marketing Copy

### Website Hero Text
{copy.get('website_hero', 'No hero text provided')}

### Call to Action
{copy.get('call_to_action', 'No CTA provided')}

### Value Statements
{self._format_list(copy.get('value_statements', []))}

"""
        
        # Target messaging
        messaging = marketing.get('target_messaging', {})
        content += f"""## Target Messaging

### Primary Audience
{messaging.get('primary_audience', 'No primary messaging provided')}

### Secondary Audience
{messaging.get('secondary_audience', 'No secondary messaging provided')}

### Pain Point Messaging
{messaging.get('pain_point_messaging', 'No pain point messaging provided')}

---
*Generated by Hackathon in a Box Presenter Agent*
"""
        return content
    
    def _generate_speaker_notes(self, pitch_content: Dict, demo_script: Dict) -> str:
        """Generate comprehensive speaker notes."""
        return f"""# Speaker Notes

## Pre-Presentation Checklist
- [ ] Test all technology and demos
- [ ] Practice presentation timing
- [ ] Prepare backup plans
- [ ] Check room setup and AV equipment
- [ ] Have business cards ready

## Opening (First 30 seconds)
**Goal**: Grab attention and establish credibility

**Key Points**:
- Introduce yourself and team
- State the problem clearly: "{pitch_content.get('problem_statement', 'Problem not defined')}"
- Preview what you'll show them

**Delivery Tips**:
- Make eye contact with judges
- Speak with confidence and energy
- Use the tagline: "{pitch_content.get('tagline', 'No tagline defined')}"

## Problem/Solution Section (1-2 minutes)
**Problem**: {pitch_content.get('problem_statement', 'Not defined')}
**Solution**: {pitch_content.get('solution_overview', 'Not defined')}

**Speaking Points**:
- Make the problem relatable
- Connect emotionally with audience
- Show clear solution-problem fit

## Demo Section ({demo_script.get('demo_duration', '3-5 minutes')})
**Key Demo Flow**:
{self._format_demo_flow(demo_script.get('demo_flow', []))}

**Demo Tips**:
- Narrate what you're doing
- Highlight key features and benefits
- Keep moving, don't get stuck on details
- Have backup screenshots ready

## Business Case (1-2 minutes)
**Market Opportunity**: {pitch_content.get('market_opportunity', {}).get('size', 'Not specified')}
**Business Model**: {pitch_content.get('business_model', 'Not defined')}
**Competitive Advantages**: {', '.join(pitch_content.get('competitive_advantages', []))}

## Closing (30 seconds)
**Next Steps**: {', '.join(pitch_content.get('next_steps', []))}
**Call to Action**: {pitch_content.get('call_to_action', 'Not defined')}

**Final Message**: End with impact - what changes if you succeed?

## Q&A Preparation
- Be honest about limitations
- Show enthusiasm for feedback
- Connect questions back to core value proposition
- If you don't know something, offer to follow up

## Timing Management
- **2 minutes**: Problem/Solution
- **3-4 minutes**: Demo
- **2 minutes**: Business case
- **1 minute**: Closing and Q&A setup

## Backup Plans
- Screenshots if demo fails
- Simplified explanation if complex features break
- Key metrics memorized in case slides fail

---
*Generated by Hackathon in a Box Presenter Agent*
"""
    
    def _generate_qa_preparation(self, pitch_content: Dict, research_data, code_artifacts) -> str:
        """Generate Q&A preparation guide."""
        return f"""# Q&A Preparation Guide

## Anticipated Questions and Responses

### Technical Questions

**Q: How does your solution technically work?**
A: Explain the core architecture and key technologies used. Reference the technical implementation.

**Q: What are the biggest technical challenges?**
A: Be honest about challenges but show how you're addressing them.

**Q: How scalable is your solution?**
A: Discuss scalability considerations from the architecture design.

**Q: What's your technology stack and why did you choose it?**
A: Explain technology choices based on hackathon constraints and future scalability.

### Business Questions

**Q: How big is the market opportunity?**
A: {research_data.market_size if research_data else 'Reference market research findings'}

**Q: Who are your competitors and how are you different?**
A: {', '.join(pitch_content.get('competitive_advantages', []))}

**Q: How will you make money?**
A: {pitch_content.get('business_model', 'Business model not fully defined')}

**Q: What's your go-to-market strategy?**
A: Focus on initial target audience and expansion plans.

### Product Questions

**Q: Who is your target customer?**
A: {pitch_content.get('target_audience', 'Target audience not specified')}

**Q: What's your user acquisition strategy?**
A: Discuss marketing approaches and user onboarding.

**Q: How do you validate demand for this solution?**
A: Reference research findings and user feedback approaches.

**Q: What features are you planning next?**
A: {', '.join(pitch_content.get('next_steps', []))}

### Team and Execution Questions

**Q: What's your team's background?**
A: Highlight relevant experience and complementary skills.

**Q: What would you do with additional funding/resources?**
A: Prioritize development areas and growth investments.

**Q: What are the biggest risks to your success?**
A: Acknowledge key risks and mitigation strategies.

**Q: How long did this take to build?**
A: Be honest about hackathon timeline and future development needs.

## General Response Strategies

### If You Don't Know the Answer
- "That's a great question. I don't have those specific details right now, but I'd love to follow up with you after the presentation."
- "We haven't fully explored that yet, but here's how I'm thinking about it..."

### If the Question is About Something Not Built Yet
- "That's definitely on our roadmap. Right now we focused on proving the core concept, but that would be a logical next step."

### If Someone Challenges Your Approach
- "I appreciate that perspective. Our thinking was [explain reasoning], but I'd love to hear more about your concerns."

### Keep Responses Focused
- Answer the specific question asked
- Connect back to your core value proposition
- Don't get lost in technical details unless specifically asked

## Body Language and Delivery Tips
- Maintain eye contact with the questioner
- Take a moment to think before responding
- Speak clearly and confidently
- Use hand gestures to emphasize points
- Thank questioners for their input

## Follow-up Strategy
- Collect contact information from interested judges/attendees
- Offer to send additional information
- Schedule follow-up meetings if there's interest
- Connect on LinkedIn with relevant contacts

---
*Generated by Hackathon in a Box Presenter Agent*
"""
    
    # Helper formatting methods
    def _format_visual_theme(self, theme: Dict) -> str:
        """Format visual theme information."""
        if not theme:
            return "Visual theme not specified"
        
        content = ""
        for key, value in theme.items():
            content += f"- **{key.replace('_', ' ').title()}**: {value}\n"
        return content
    
    def _format_demo_flow(self, demo_flow: list) -> str:
        """Format demo flow information."""
        if not demo_flow:
            return "Demo flow not specified"
        
        content = ""
        for step in demo_flow:
            content += f"""
### {step.get('section', 'Unnamed Section')} ({step.get('duration', 'No timing')})
**Key Message**: {step.get('key_message', 'No key message')}
**Talking Points**: {', '.join(step.get('talking_points', []))}
**Actions**: {', '.join(step.get('actions', []))}
"""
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
