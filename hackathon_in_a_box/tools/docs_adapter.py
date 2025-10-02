"""
Document and presentation adapter for creating slides, documents, and presentations.

Provides functionality to create PowerPoint presentations, generate documents,
and manage presentation materials with graceful fallbacks.
"""

import logging
from pathlib import Path
from typing import Dict, List, Optional, Any
import json

try:
    from pptx import Presentation
    from pptx.util import Inches
    from pptx.enum.text import PP_ALIGN
    PPTX_AVAILABLE = True
except ImportError:
    PPTX_AVAILABLE = False
    Presentation = None

logger = logging.getLogger(__name__)


class DocsAdapter:
    """
    Document and presentation adapter with fallback functionality.
    
    Provides PowerPoint generation, document creation, and presentation management.
    Falls back to text-based formats when PowerPoint is not available.
    """
    
    def __init__(self):
        """Initialize docs adapter."""
        self.available = PPTX_AVAILABLE
        
        if not PPTX_AVAILABLE:
            logger.warning("python-pptx not installed - PowerPoint generation disabled")
        else:
            logger.info("Documents adapter initialized successfully")
    
    def create_pitch_deck(
        self,
        project_name: str,
        project_data: Dict[str, Any],
        output_path: Path
    ) -> Optional[str]:
        """
        Create a pitch deck PowerPoint presentation.
        
        Args:
            project_name: Project name
            project_data: Project information and data
            output_path: Output file path
            
        Returns:
            Path to created presentation, None if failed
        """
        if not self.available:
            return self._create_pitch_deck_fallback(project_name, project_data, output_path)
        
        try:
            prs = Presentation()
            
            # Slide 1: Title
            self._add_title_slide(prs, project_name, project_data.get("tagline", ""))
            
            # Slide 2: Problem
            self._add_content_slide(
                prs,
                "The Problem",
                project_data.get("problem", ["Problem statement goes here"])
            )
            
            # Slide 3: Solution
            self._add_content_slide(
                prs,
                "Our Solution",
                project_data.get("solution", ["Solution description goes here"])
            )
            
            # Slide 4: Market Opportunity
            self._add_content_slide(
                prs,
                "Market Opportunity",
                project_data.get("market", ["Market analysis goes here"])
            )
            
            # Slide 5: Product Demo
            self._add_content_slide(
                prs,
                "Product Demo",
                ["Live demonstration", "Key features walkthrough", "User experience"]
            )
            
            # Slide 6: Technology Stack
            self._add_content_slide(
                prs,
                "Technology Stack",
                project_data.get("tech_stack", ["Technology overview goes here"])
            )
            
            # Slide 7: Business Model
            self._add_content_slide(
                prs,
                "Business Model",
                project_data.get("business_model", ["Revenue streams", "Monetization strategy"])
            )
            
            # Slide 8: Next Steps
            self._add_content_slide(
                prs,
                "Next Steps",
                project_data.get("next_steps", ["Roadmap", "Future development", "Launch plan"])
            )
            
            # Save presentation
            prs.save(str(output_path))
            logger.info(f"Created pitch deck: {output_path}")
            return str(output_path)
            
        except Exception as e:
            logger.error(f"Failed to create pitch deck: {e}")
            return self._create_pitch_deck_fallback(project_name, project_data, output_path)
    
    def _add_title_slide(self, prs, title: str, subtitle: str) -> None:
        """Add a title slide to the presentation."""
        slide_layout = prs.slide_layouts[0]  # Title slide layout
        slide = prs.slides.add_slide(slide_layout)
        
        title_placeholder = slide.shapes.title
        subtitle_placeholder = slide.placeholders[1]
        
        title_placeholder.text = title
        subtitle_placeholder.text = subtitle or "Hackathon Project Presentation"
    
    def _add_content_slide(self, prs, title: str, content: List[str]) -> None:
        """Add a content slide with bullet points."""
        slide_layout = prs.slide_layouts[1]  # Content slide layout
        slide = prs.slides.add_slide(slide_layout)
        
        title_placeholder = slide.shapes.title
        content_placeholder = slide.placeholders[1]
        
        title_placeholder.text = title
        
        text_frame = content_placeholder.text_frame
        text_frame.clear()
        
        for i, item in enumerate(content):
            if i == 0:
                p = text_frame.paragraphs[0]
            else:
                p = text_frame.add_paragraph()
            p.text = item
            p.level = 0
    
    def _create_pitch_deck_fallback(
        self,
        project_name: str,
        project_data: Dict[str, Any],
        output_path: Path
    ) -> Optional[str]:
        """Create a text-based pitch deck when PowerPoint is not available."""
        try:
            # Change extension to .txt for fallback
            text_path = output_path.with_suffix('.txt')
            
            content = f"""
# {project_name} - Pitch Deck

## Slide 1: Title
- Project: {project_name}
- Tagline: {project_data.get('tagline', 'Hackathon Project Presentation')}

## Slide 2: The Problem
{self._format_list(project_data.get('problem', ['Problem statement goes here']))}

## Slide 3: Our Solution
{self._format_list(project_data.get('solution', ['Solution description goes here']))}

## Slide 4: Market Opportunity
{self._format_list(project_data.get('market', ['Market analysis goes here']))}

## Slide 5: Product Demo
- Live demonstration
- Key features walkthrough
- User experience

## Slide 6: Technology Stack
{self._format_list(project_data.get('tech_stack', ['Technology overview goes here']))}

## Slide 7: Business Model
{self._format_list(project_data.get('business_model', ['Revenue streams', 'Monetization strategy']))}

## Slide 8: Next Steps
{self._format_list(project_data.get('next_steps', ['Roadmap', 'Future development', 'Launch plan']))}
"""
            
            with open(text_path, 'w', encoding='utf-8') as f:
                f.write(content)
            
            logger.info(f"Created text-based pitch deck: {text_path}")
            return str(text_path)
            
        except Exception as e:
            logger.error(f"Failed to create fallback pitch deck: {e}")
            return None
    
    def _format_list(self, items: List[str]) -> str:
        """Format a list of items as bullet points."""
        return '\n'.join(f"- {item}" for item in items)
    
    def create_executive_summary(
        self,
        project_name: str,
        project_data: Dict[str, Any],
        output_path: Path
    ) -> Optional[str]:
        """
        Create an executive summary document.
        
        Args:
            project_name: Project name
            project_data: Project information
            output_path: Output file path
            
        Returns:
            Path to created document, None if failed
        """
        try:
            summary = f"""
# {project_name} - Executive Summary

## Project Overview
{project_data.get('description', 'Project description not available')}

## Problem Statement
{project_data.get('problem_statement', 'Problem statement not available')}

## Solution
{project_data.get('solution_description', 'Solution description not available')}

## Market Opportunity
- Target Market: {project_data.get('target_market', 'Not specified')}
- Market Size: {project_data.get('market_size', 'Not specified')}
- Competitive Advantage: {project_data.get('competitive_advantage', 'Not specified')}

## Technology Implementation
{self._format_tech_stack(project_data.get('tech_stack', []))}

## Key Features
{self._format_list(project_data.get('key_features', ['Features not specified']))}

## Business Model
{project_data.get('business_model_description', 'Business model not specified')}

## Implementation Timeline
{self._format_list(project_data.get('timeline', ['Timeline not specified']))}

## Success Metrics
{self._format_list(project_data.get('success_metrics', ['Metrics not specified']))}

## Next Steps
{self._format_list(project_data.get('next_steps', ['Next steps not specified']))}

---
Generated by Hackathon in a Box
Date: {project_data.get('generated_date', 'Not specified')}
"""
            
            with open(output_path, 'w', encoding='utf-8') as f:
                f.write(summary)
            
            logger.info(f"Created executive summary: {output_path}")
            return str(output_path)
            
        except Exception as e:
            logger.error(f"Failed to create executive summary: {e}")
            return None
    
    def _format_tech_stack(self, tech_stack: List[str]) -> str:
        """Format technology stack information."""
        if not tech_stack:
            return "Technology stack not specified"
        
        categories = {
            "Frontend": [],
            "Backend": [],
            "Database": [],
            "Infrastructure": [],
            "Other": []
        }
        
        # Simple categorization based on common technologies
        for tech in tech_stack:
            tech_lower = tech.lower()
            if any(t in tech_lower for t in ['react', 'vue', 'angular', 'html', 'css', 'javascript']):
                categories["Frontend"].append(tech)
            elif any(t in tech_lower for t in ['python', 'node', 'java', 'go', 'rust', 'django', 'flask']):
                categories["Backend"].append(tech)
            elif any(t in tech_lower for t in ['postgres', 'mysql', 'mongodb', 'redis', 'sqlite']):
                categories["Database"].append(tech)
            elif any(t in tech_lower for t in ['docker', 'kubernetes', 'aws', 'azure', 'gcp']):
                categories["Infrastructure"].append(tech)
            else:
                categories["Other"].append(tech)
        
        result = []
        for category, techs in categories.items():
            if techs:
                result.append(f"- {category}: {', '.join(techs)}")
        
        return '\n'.join(result) if result else "Technology stack not categorized"
    
    def create_demo_script(
        self,
        project_name: str,
        features: List[str],
        output_path: Path
    ) -> Optional[str]:
        """
        Create a demo script for presentations.
        
        Args:
            project_name: Project name
            features: List of features to demonstrate
            output_path: Output file path
            
        Returns:
            Path to created script, None if failed
        """
        try:
            script = f"""
# {project_name} - Demo Script

## Introduction (30 seconds)
"Hi everyone! I'm excited to present {project_name}, our hackathon project.
Let me show you what we've built and how it solves [PROBLEM]."

## Problem Setup (30 seconds)
"First, let me explain the problem we're addressing:
[Describe the problem clearly and why it matters]"

## Solution Overview (45 seconds)
"Our solution is {project_name}, which [brief solution description].
Let me walk you through the key features:"

"""
            
            # Add feature demonstrations
            time_per_feature = max(30, 120 // len(features)) if features else 60
            
            for i, feature in enumerate(features, 1):
                script += f"""
## Feature {i}: {feature} ({time_per_feature} seconds)
"Now let me show you {feature.lower()}:
[Demonstrate the feature step by step]
[Highlight the value proposition]"

"""
            
            script += """
## Conclusion (30 seconds)
"In summary, {project_name} [recap key benefits].
This is just the beginning - we're excited about [future plans].
Thank you! Any questions?"

## Q&A Preparation
- Be ready to explain technical architecture
- Prepare for questions about scalability
- Have backup slides for business model questions
- Know your competition and differentiators

## Demo Tips
- Practice the demo multiple times
- Have a backup plan if technology fails
- Keep slides minimal and visual
- Tell a story, don't just list features
- End with a clear call to action
""".replace("{project_name}", project_name)
            
            with open(output_path, 'w', encoding='utf-8') as f:
                f.write(script)
            
            logger.info(f"Created demo script: {output_path}")
            return str(output_path)
            
        except Exception as e:
            logger.error(f"Failed to create demo script: {e}")
            return None
    
    def get_status(self) -> Dict[str, Any]:
        """
        Get docs adapter status information.
        
        Returns:
            Status dictionary
        """
        return {
            "available": self.available,
            "pptx_installed": PPTX_AVAILABLE,
            "supported_formats": ["pptx", "txt", "md"] if self.available else ["txt", "md"]
        }
