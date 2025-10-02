"""
Designer agent for UI/UX design, wireframes, and visual design.

This agent creates user interface designs, wireframes, mockups, and design systems
based on user personas and product requirements.
"""

import json
import logging
from typing import Any, Dict

from langchain.schema import HumanMessage, SystemMessage

from .base import BaseAgent
from ..models.state import HackathonState, AgentResult, AgentStatus, DesignSpecs
from ..config import Config

logger = logging.getLogger(__name__)


class DesignerAgent(BaseAgent):
    """
    Designer agent for UI/UX design and visual design creation.
    
    Responsibilities:
    - User experience design
    - User interface design
    - Wireframe creation
    - Mockup generation
    - Design system definition
    - Accessibility considerations
    """
    
    def __init__(self, config: Config):
        """Initialize designer agent."""
        super().__init__(config, "designer")
    
    async def execute(self, state: HackathonState) -> AgentResult:
        """
        Execute design tasks including UX/UI design and wireframing.
        
        Args:
            state: Current hackathon state
            
        Returns:
            AgentResult with design specifications and artifacts
        """
        try:
            project_name = state.project_name
            research_data = state.research_data
            requirements = state.requirements
            
            # Create user experience design
            ux_design = await self._create_ux_design(project_name, research_data, requirements)
            
            # Design user interface
            ui_design = await self._create_ui_design(project_name, ux_design, research_data)
            
            # Create wireframes
            wireframes = await self._create_wireframes(project_name, ux_design, ui_design)
            
            # Generate design system
            design_system = await self._create_design_system(project_name, ui_design)
            
            # Create accessibility guidelines
            accessibility = await self._create_accessibility_guidelines(project_name, ui_design)
            
            # Generate responsive design specifications
            responsive_specs = await self._create_responsive_specifications(project_name, ui_design)
            
            # Create design specs object
            design_specs = DesignSpecs(
                wireframes=[],  # Will be populated with file paths
                mockups=[],     # Will be populated with file paths
                user_flow=ux_design.get("user_flow", ""),
                design_system=design_system,
                accessibility_notes=accessibility.get("guidelines", [])
            )
            
            # Save artifacts
            artifacts = []
            
            # Save UX design document
            ux_doc = self._generate_ux_document(ux_design)
            ux_path = self._save_artifact(ux_doc, "ux_design.md", state)
            artifacts.append(ux_path)
            
            # Save UI design specifications
            ui_doc = self._generate_ui_document(ui_design)
            ui_path = self._save_artifact(ui_doc, "ui_specifications.md", state)
            artifacts.append(ui_path)
            
            # Save wireframes document
            wireframes_doc = self._generate_wireframes_document(wireframes)
            wireframes_path = self._save_artifact(wireframes_doc, "wireframes.md", state)
            artifacts.append(wireframes_path)
            design_specs.wireframes.append(wireframes_path)
            
            # Save design system
            design_system_doc = self._generate_design_system_document(design_system)
            design_system_path = self._save_artifact(design_system_doc, "design_system.md", state)
            artifacts.append(design_system_path)
            
            # Save accessibility guidelines
            accessibility_doc = self._generate_accessibility_document(accessibility)
            accessibility_path = self._save_artifact(accessibility_doc, "accessibility_guidelines.md", state)
            artifacts.append(accessibility_path)
            
            # Save responsive design specs
            responsive_doc = self._generate_responsive_document(responsive_specs)
            responsive_path = self._save_artifact(responsive_doc, "responsive_design.md", state)
            artifacts.append(responsive_path)
            
            # Generate CSS framework/starter
            css_framework = self._generate_css_framework(design_system)
            css_path = self._save_artifact(css_framework, "design_framework.css", state)
            artifacts.append(css_path)
            
            # Generate HTML prototypes
            html_prototypes = self._generate_html_prototypes(wireframes, design_system)
            for page_name, html_content in html_prototypes.items():
                html_path = self._save_artifact(html_content, f"{page_name}.html", state)
                artifacts.append(html_path)
                design_specs.mockups.append(html_path)
            
            # Update state
            state.design_specs = design_specs
            
            return self.create_result(
                status=AgentStatus.COMPLETED,
                output={
                    "ux_design": ux_design,
                    "ui_design": ui_design,
                    "wireframes": wireframes,
                    "design_system": design_system,
                    "accessibility": accessibility,
                    "responsive_specs": responsive_specs
                },
                artifacts=artifacts
            )
            
        except Exception as e:
            logger.error(f"Designer agent execution failed: {e}", exc_info=True)
            return self.create_result(
                status=AgentStatus.FAILED,
                errors=[str(e)]
            )
    
    async def _create_ux_design(self, project_name: str, research_data, requirements) -> Dict[str, Any]:
        """Create user experience design based on research and requirements."""
        user_personas = []
        if research_data and research_data.user_personas:
            user_personas = [f"Persona: {persona}" for persona in research_data.user_personas[:3]]
        
        key_features = []
        if requirements and requirements.key_features:
            key_features = requirements.key_features
        
        system_prompt = self._create_system_prompt(
            "You are a UX designer creating user experience designs for a hackathon project.",
            f"""
Project: {project_name}
User Personas: {user_personas}
Key Features: {key_features}

Create a comprehensive UX design including:
- User journey mapping
- Information architecture
- User flow diagrams
- Interaction patterns
- Navigation structure
- Content strategy

Respond with valid JSON in this format:
{{
    "user_journey": {{
        "stages": ["awareness", "consideration", "onboarding", "usage", "advocacy"],
        "touchpoints": ["touchpoint1", "touchpoint2"],
        "pain_points": ["pain1", "pain2"],
        "opportunities": ["opportunity1", "opportunity2"]
    }},
    "information_architecture": {{
        "main_sections": ["section1", "section2"],
        "navigation_hierarchy": {{"level1": ["item1", "item2"]}},
        "content_structure": "description of content organization"
    }},
    "user_flow": "detailed user flow description",
    "interaction_patterns": ["pattern1", "pattern2"],
    "key_screens": ["screen1", "screen2", "screen3"],
    "navigation_strategy": "navigation approach description"
}}
"""
        )
        
        messages = [
            SystemMessage(content=system_prompt),
            HumanMessage(content=f"Create UX design for {project_name}")
        ]
        
        response = await self.llm.ainvoke(messages)
        return self._extract_json_from_response(response.content)
    
    async def _create_ui_design(self, project_name: str, ux_design: Dict, research_data) -> Dict[str, Any]:
        """Create user interface design specifications."""
        system_prompt = self._create_system_prompt(
            "You are a UI designer creating visual design specifications.",
            f"""
Project: {project_name}
Key Screens: {ux_design.get('key_screens', [])}
Interaction Patterns: {ux_design.get('interaction_patterns', [])}

Create UI design specifications including:
- Visual hierarchy
- Color palette
- Typography system
- Component library
- Layout grids
- Visual style guide

Respond with valid JSON in this format:
{{
    "visual_hierarchy": {{
        "primary_elements": ["element1", "element2"],
        "secondary_elements": ["element3", "element4"],
        "hierarchy_principles": ["principle1", "principle2"]
    }},
    "color_palette": {{
        "primary": "#hexcolor",
        "secondary": "#hexcolor", 
        "accent": "#hexcolor",
        "neutral": ["#color1", "#color2", "#color3"],
        "semantic": {{"success": "#hexcolor", "warning": "#hexcolor", "error": "#hexcolor"}}
    }},
    "typography": {{
        "heading_font": "font family",
        "body_font": "font family",
        "font_scale": ["h1", "h2", "h3", "body", "small"],
        "font_weights": ["regular", "medium", "bold"]
    }},
    "components": ["button", "card", "form", "navigation", "modal"],
    "layout_system": {{
        "grid_columns": 12,
        "breakpoints": {{"mobile": "320px", "tablet": "768px", "desktop": "1024px"}},
        "spacing_scale": ["4px", "8px", "16px", "24px", "32px", "48px"]
    }},
    "visual_style": "modern/minimalist/bold/playful"
}}
"""
        )
        
        messages = [
            SystemMessage(content=system_prompt),
            HumanMessage(content=f"Create UI design for {project_name}")
        ]
        
        response = await self.llm.ainvoke(messages)
        return self._extract_json_from_response(response.content)
    
    async def _create_wireframes(self, project_name: str, ux_design: Dict, ui_design: Dict) -> Dict[str, Any]:
        """Create wireframe specifications for key screens."""
        key_screens = ux_design.get('key_screens', ['homepage', 'dashboard', 'profile'])
        
        system_prompt = self._create_system_prompt(
            "You are a designer creating detailed wireframe specifications.",
            f"""
Project: {project_name}
Key Screens: {key_screens}
Components: {ui_design.get('components', [])}

Create detailed wireframes for each key screen including:
- Layout structure
- Content blocks
- Navigation elements
- Interactive elements
- Content hierarchy

Respond with valid JSON in this format:
{{
    "wireframes": [
        {{
            "screen_name": "homepage",
            "layout": {{
                "header": {{"elements": ["logo", "navigation", "user_menu"]}},
                "main": {{"sections": ["hero", "features", "testimonials"]}},
                "footer": {{"elements": ["links", "contact", "social"]}}
            }},
            "content_blocks": ["block1", "block2"],
            "interactions": ["click", "hover", "scroll"],
            "responsive_behavior": "how it adapts to mobile"
        }}
    ],
    "common_elements": {{
        "header": "header description",
        "navigation": "navigation structure",
        "footer": "footer content"
    }},
    "interaction_notes": ["note1", "note2"]
}}
"""
        )
        
        messages = [
            SystemMessage(content=system_prompt),
            HumanMessage(content=f"Create wireframes for {project_name}")
        ]
        
        response = await self.llm.ainvoke(messages)
        return self._extract_json_from_response(response.content)
    
    async def _create_design_system(self, project_name: str, ui_design: Dict) -> Dict[str, Any]:
        """Create a comprehensive design system."""
        system_prompt = self._create_system_prompt(
            "You are a design systems specialist creating a cohesive design system.",
            f"""
Project: {project_name}
Color Palette: {ui_design.get('color_palette', {})}
Typography: {ui_design.get('typography', {})}
Components: {ui_design.get('components', [])}

Create a design system including:
- Design tokens
- Component specifications
- Usage guidelines
- Interaction states
- Accessibility considerations

Respond with valid JSON in this format:
{{
    "design_tokens": {{
        "colors": {{"primary": "#color", "secondary": "#color"}},
        "spacing": {{"xs": "4px", "sm": "8px", "md": "16px"}},
        "typography": {{"font_size_base": "16px", "line_height_base": "1.5"}},
        "shadows": {{"sm": "shadow", "md": "shadow", "lg": "shadow"}},
        "borders": {{"radius": "4px", "width": "1px"}}
    }},
    "components": [
        {{
            "name": "Button",
            "variants": ["primary", "secondary", "outline"],
            "states": ["default", "hover", "active", "disabled"],
            "sizes": ["small", "medium", "large"],
            "usage": "when to use this component"
        }}
    ],
    "patterns": [
        {{
            "name": "Form Layout",
            "description": "how forms should be structured",
            "components": ["input", "label", "button"],
            "guidelines": ["guideline1", "guideline2"]
        }}
    ],
    "accessibility": {{
        "contrast_ratios": "WCAG AA compliance",
        "focus_indicators": "visible focus states",
        "keyboard_navigation": "tab order and shortcuts"
    }}
}}
"""
        )
        
        messages = [
            SystemMessage(content=system_prompt),
            HumanMessage(content=f"Create design system for {project_name}")
        ]
        
        response = await self.llm.ainvoke(messages)
        return self._extract_json_from_response(response.content)
    
    async def _create_accessibility_guidelines(self, project_name: str, ui_design: Dict) -> Dict[str, Any]:
        """Create accessibility guidelines and specifications."""
        system_prompt = self._create_system_prompt(
            "You are an accessibility specialist creating WCAG-compliant guidelines.",
            f"""
Project: {project_name}
Color Palette: {ui_design.get('color_palette', {})}

Create accessibility guidelines covering:
- WCAG 2.1 AA compliance
- Color contrast requirements
- Keyboard navigation
- Screen reader compatibility
- Alternative text guidelines
- Focus management

Respond with valid JSON in this format:
{{
    "guidelines": [
        "All interactive elements must be keyboard accessible",
        "Color contrast ratios must meet WCAG AA standards",
        "Images must have descriptive alt text"
    ],
    "color_contrast": {{
        "text_background": "contrast ratio",
        "interactive_elements": "contrast requirements"
    }},
    "keyboard_navigation": {{
        "tab_order": "logical tab sequence",
        "shortcuts": ["shortcut1", "shortcut2"],
        "focus_indicators": "visible focus states"
    }},
    "screen_reader": {{
        "aria_labels": "label requirements",
        "headings": "heading hierarchy",
        "landmarks": "page landmarks"
    }},
    "testing_checklist": ["check1", "check2", "check3"]
}}
"""
        )
        
        messages = [
            SystemMessage(content=system_prompt),
            HumanMessage(content=f"Create accessibility guidelines for {project_name}")
        ]
        
        response = await self.llm.ainvoke(messages)
        return self._extract_json_from_response(response.content)
    
    async def _create_responsive_specifications(self, project_name: str, ui_design: Dict) -> Dict[str, Any]:
        """Create responsive design specifications."""
        layout_system = ui_design.get('layout_system', {})
        
        system_prompt = self._create_system_prompt(
            "You are a responsive design specialist creating multi-device specifications.",
            f"""
Project: {project_name}
Breakpoints: {layout_system.get('breakpoints', {})}
Grid System: {layout_system.get('grid_columns', 12)} columns

Create responsive design specifications including:
- Breakpoint strategy
- Layout adaptations
- Typography scaling
- Component behavior
- Touch targets

Respond with valid JSON in this format:
{{
    "breakpoint_strategy": {{
        "mobile_first": true,
        "breakpoints": {{"mobile": "320px", "tablet": "768px", "desktop": "1024px"}},
        "approach": "progressive enhancement"
    }},
    "layout_adaptations": [
        {{
            "breakpoint": "mobile",
            "changes": ["single column", "stacked navigation", "larger touch targets"]
        }}
    ],
    "typography_scaling": {{
        "mobile": {{"base": "14px", "scale": "1.2"}},
        "tablet": {{"base": "16px", "scale": "1.25"}},
        "desktop": {{"base": "16px", "scale": "1.333"}}
    }},
    "component_behavior": [
        {{
            "component": "navigation",
            "mobile": "hamburger menu",
            "tablet": "horizontal tabs",
            "desktop": "full navigation bar"
        }}
    ],
    "touch_targets": {{
        "minimum_size": "44px",
        "spacing": "8px between targets"
    }}
}}
"""
        )
        
        messages = [
            SystemMessage(content=system_prompt),
            HumanMessage(content=f"Create responsive specifications for {project_name}")
        ]
        
        response = await self.llm.ainvoke(messages)
        return self._extract_json_from_response(response.content)
    
    def _generate_ux_document(self, ux_design: Dict) -> str:
        """Generate UX design document."""
        return f"""# User Experience Design

## User Journey
{self._format_user_journey(ux_design.get('user_journey', {}))}

## Information Architecture
{self._format_information_architecture(ux_design.get('information_architecture', {}))}

## User Flow
{ux_design.get('user_flow', 'User flow not defined')}

## Interaction Patterns
{self._format_list(ux_design.get('interaction_patterns', []))}

## Key Screens
{self._format_list(ux_design.get('key_screens', []))}

## Navigation Strategy
{ux_design.get('navigation_strategy', 'Navigation strategy not defined')}

---
*Generated by Hackathon in a Box Designer Agent*
"""
    
    def _generate_ui_document(self, ui_design: Dict) -> str:
        """Generate UI design specifications document."""
        return f"""# User Interface Design Specifications

## Visual Hierarchy
{self._format_visual_hierarchy(ui_design.get('visual_hierarchy', {}))}

## Color Palette
{self._format_color_palette(ui_design.get('color_palette', {}))}

## Typography System
{self._format_typography(ui_design.get('typography', {}))}

## Component Library
{self._format_list(ui_design.get('components', []))}

## Layout System
{self._format_layout_system(ui_design.get('layout_system', {}))}

## Visual Style
{ui_design.get('visual_style', 'Visual style not defined')}

---
*Generated by Hackathon in a Box Designer Agent*
"""
    
    def _generate_wireframes_document(self, wireframes: Dict) -> str:
        """Generate wireframes document."""
        content = "# Wireframes\n\n"
        
        for wireframe in wireframes.get('wireframes', []):
            content += f"""## {wireframe.get('screen_name', 'Unnamed Screen').title()}

### Layout Structure
{self._format_layout(wireframe.get('layout', {}))}

### Content Blocks
{self._format_list(wireframe.get('content_blocks', []))}

### Interactions
{self._format_list(wireframe.get('interactions', []))}

### Responsive Behavior
{wireframe.get('responsive_behavior', 'Not specified')}

---
"""
        
        content += f"""
## Common Elements
{self._format_common_elements(wireframes.get('common_elements', {}))}

## Interaction Notes
{self._format_list(wireframes.get('interaction_notes', []))}

---
*Generated by Hackathon in a Box Designer Agent*
"""
        return content
    
    def _generate_design_system_document(self, design_system: Dict) -> str:
        """Generate design system document."""
        content = "# Design System\n\n"
        
        # Design tokens
        content += "## Design Tokens\n"
        tokens = design_system.get('design_tokens', {})
        for category, values in tokens.items():
            content += f"\n### {category.replace('_', ' ').title()}\n"
            if isinstance(values, dict):
                for key, value in values.items():
                    content += f"- **{key}**: {value}\n"
            else:
                content += f"- {values}\n"
        
        # Components
        content += "\n## Components\n\n"
        for component in design_system.get('components', []):
            content += f"""### {component.get('name', 'Unnamed Component')}

**Variants**: {', '.join(component.get('variants', []))}
**States**: {', '.join(component.get('states', []))}
**Sizes**: {', '.join(component.get('sizes', []))}

**Usage**: {component.get('usage', 'Usage guidelines not provided')}

"""
        
        # Patterns
        content += "## Design Patterns\n\n"
        for pattern in design_system.get('patterns', []):
            content += f"""### {pattern.get('name', 'Unnamed Pattern')}
{pattern.get('description', 'Description not provided')}

**Components**: {', '.join(pattern.get('components', []))}

**Guidelines**:
{self._format_list(pattern.get('guidelines', []))}

"""
        
        content += "\n---\n*Generated by Hackathon in a Box Designer Agent*"
        return content
    
    def _generate_accessibility_document(self, accessibility: Dict) -> str:
        """Generate accessibility guidelines document."""
        return f"""# Accessibility Guidelines

## WCAG Compliance Guidelines
{self._format_list(accessibility.get('guidelines', []))}

## Color Contrast Requirements
{self._format_dict(accessibility.get('color_contrast', {}))}

## Keyboard Navigation
{self._format_dict(accessibility.get('keyboard_navigation', {}))}

## Screen Reader Compatibility
{self._format_dict(accessibility.get('screen_reader', {}))}

## Testing Checklist
{self._format_list(accessibility.get('testing_checklist', []))}

---
*Generated by Hackathon in a Box Designer Agent*
"""
    
    def _generate_responsive_document(self, responsive_specs: Dict) -> str:
        """Generate responsive design document."""
        content = "# Responsive Design Specifications\n\n"
        
        # Breakpoint strategy
        strategy = responsive_specs.get('breakpoint_strategy', {})
        content += f"""## Breakpoint Strategy
- **Approach**: {strategy.get('approach', 'Not specified')}
- **Mobile First**: {strategy.get('mobile_first', False)}

### Breakpoints
"""
        for name, size in strategy.get('breakpoints', {}).items():
            content += f"- **{name.title()}**: {size}\n"
        
        # Layout adaptations
        content += "\n## Layout Adaptations\n\n"
        for adaptation in responsive_specs.get('layout_adaptations', []):
            content += f"""### {adaptation.get('breakpoint', 'Unknown').title()}
{self._format_list(adaptation.get('changes', []))}

"""
        
        # Typography scaling
        content += "## Typography Scaling\n\n"
        for breakpoint, settings in responsive_specs.get('typography_scaling', {}).items():
            content += f"### {breakpoint.title()}\n"
            for key, value in settings.items():
                content += f"- **{key.replace('_', ' ').title()}**: {value}\n"
            content += "\n"
        
        # Component behavior
        content += "## Component Responsive Behavior\n\n"
        for component in responsive_specs.get('component_behavior', []):
            content += f"""### {component.get('component', 'Unnamed Component').title()}
- **Mobile**: {component.get('mobile', 'Not specified')}
- **Tablet**: {component.get('tablet', 'Not specified')}
- **Desktop**: {component.get('desktop', 'Not specified')}

"""
        
        # Touch targets
        touch = responsive_specs.get('touch_targets', {})
        content += f"""## Touch Target Guidelines
- **Minimum Size**: {touch.get('minimum_size', 'Not specified')}
- **Spacing**: {touch.get('spacing', 'Not specified')}

---
*Generated by Hackathon in a Box Designer Agent*
"""
        return content
    
    def _generate_css_framework(self, design_system: Dict) -> str:
        """Generate CSS framework based on design system."""
        tokens = design_system.get('design_tokens', {})
        colors = tokens.get('colors', {})
        spacing = tokens.get('spacing', {})
        typography = tokens.get('typography', {})
        
        css = """/* Design System CSS Framework */

/* CSS Custom Properties (Design Tokens) */
:root {
"""
        
        # Colors
        for name, value in colors.items():
            css += f"  --color-{name}: {value};\n"
        
        # Spacing
        for name, value in spacing.items():
            css += f"  --spacing-{name}: {value};\n"
        
        # Typography
        for name, value in typography.items():
            css += f"  --{name.replace('_', '-')}: {value};\n"
        
        css += """}\n
/* Base Styles */
* {
  box-sizing: border-box;
}

body {
  font-family: var(--font-family-base, system-ui, sans-serif);
  font-size: var(--font-size-base, 16px);
  line-height: var(--line-height-base, 1.5);
  color: var(--color-text, #333);
  margin: 0;
  padding: 0;
}

/* Utility Classes */
.container {
  max-width: 1200px;
  margin: 0 auto;
  padding: 0 var(--spacing-md, 16px);
}

.btn {
  display: inline-block;
  padding: var(--spacing-sm, 8px) var(--spacing-md, 16px);
  background: var(--color-primary, #007bff);
  color: white;
  text-decoration: none;
  border: none;
  border-radius: var(--border-radius, 4px);
  cursor: pointer;
  font-size: var(--font-size-base, 16px);
}

.btn:hover {
  background: var(--color-primary-dark, #0056b3);
}

.btn-secondary {
  background: var(--color-secondary, #6c757d);
}

.text-center { text-align: center; }
.text-left { text-align: left; }
.text-right { text-align: right; }

/* Responsive Grid */
.grid {
  display: grid;
  gap: var(--spacing-md, 16px);
}

.grid-cols-1 { grid-template-columns: 1fr; }
.grid-cols-2 { grid-template-columns: repeat(2, 1fr); }
.grid-cols-3 { grid-template-columns: repeat(3, 1fr); }

@media (max-width: 768px) {
  .grid-cols-2,
  .grid-cols-3 {
    grid-template-columns: 1fr;
  }
}

/* Spacing Utilities */
"""
        
        for name, value in spacing.items():
            css += f".m-{name} {{ margin: {value}; }}\n"
            css += f".p-{name} {{ padding: {value}; }}\n"
        
        css += "\n/* Component Styles will be added by developers */\n"
        
        return css
    
    def _generate_html_prototypes(self, wireframes: Dict, design_system: Dict) -> Dict[str, str]:
        """Generate HTML prototypes for wireframes."""
        prototypes = {}
        
        for wireframe in wireframes.get('wireframes', []):
            screen_name = wireframe.get('screen_name', 'untitled')
            layout = wireframe.get('layout', {})
            
            html = f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{screen_name.title()} - Prototype</title>
    <link rel="stylesheet" href="design_framework.css">
    <style>
        /* Screen-specific styles */
        .prototype-header {{
            background: var(--color-primary, #007bff);
            color: white;
            padding: var(--spacing-md, 16px);
        }}
        .prototype-main {{
            padding: var(--spacing-lg, 24px);
        }}
        .prototype-footer {{
            background: var(--color-neutral-light, #f8f9fa);
            padding: var(--spacing-md, 16px);
            text-align: center;
        }}
    </style>
</head>
<body>
"""
            
            # Generate header
            if 'header' in layout:
                html += """    <header class="prototype-header">
        <div class="container">
            <nav>
                <h1>Project Logo</h1>
                <ul style="list-style: none; display: flex; gap: 1rem; margin: 0; padding: 0;">
"""
                for element in layout['header'].get('elements', []):
                    html += f"                    <li><a href='#'>{element.replace('_', ' ').title()}</a></li>\n"
                
                html += """                </ul>
            </nav>
        </div>
    </header>
"""
            
            # Generate main content
            html += """    <main class="prototype-main">
        <div class="container">
"""
            
            if 'main' in layout:
                for section in layout['main'].get('sections', []):
                    html += f"""            <section class="section-{section}">
                <h2>{section.replace('_', ' ').title()}</h2>
                <p>This is the {section} section. Content will be added by developers.</p>
            </section>
"""
            
            html += """        </div>
    </main>
"""
            
            # Generate footer
            if 'footer' in layout:
                html += """    <footer class="prototype-footer">
        <div class="container">
"""
                for element in layout['footer'].get('elements', []):
                    html += f"            <div class='footer-{element}'>{element.replace('_', ' ').title()}</div>\n"
                
                html += """        </div>
    </footer>
"""
            
            html += """
    <script>
        // Basic interactivity placeholder
        console.log('Prototype loaded for """ + screen_name + """');
    </script>
</body>
</html>"""
            
            prototypes[screen_name] = html
        
        return prototypes
    
    # Helper formatting methods
    def _format_user_journey(self, journey: Dict) -> str:
        """Format user journey information."""
        if not journey:
            return "User journey not defined"
        
        content = ""
        for key, value in journey.items():
            content += f"\n### {key.replace('_', ' ').title()}\n"
            if isinstance(value, list):
                content += self._format_list(value) + "\n"
            else:
                content += f"{value}\n"
        return content
    
    def _format_information_architecture(self, ia: Dict) -> str:
        """Format information architecture."""
        if not ia:
            return "Information architecture not defined"
        
        content = ""
        for key, value in ia.items():
            content += f"\n### {key.replace('_', ' ').title()}\n"
            if isinstance(value, list):
                content += self._format_list(value) + "\n"
            elif isinstance(value, dict):
                content += self._format_dict(value) + "\n"
            else:
                content += f"{value}\n"
        return content
    
    def _format_visual_hierarchy(self, hierarchy: Dict) -> str:
        """Format visual hierarchy information."""
        content = ""
        for key, value in hierarchy.items():
            content += f"\n### {key.replace('_', ' ').title()}\n"
            if isinstance(value, list):
                content += self._format_list(value) + "\n"
            else:
                content += f"{value}\n"
        return content
    
    def _format_color_palette(self, palette: Dict) -> str:
        """Format color palette information."""
        content = ""
        for category, colors in palette.items():
            content += f"\n### {category.replace('_', ' ').title()}\n"
            if isinstance(colors, dict):
                for name, color in colors.items():
                    content += f"- **{name}**: {color}\n"
            elif isinstance(colors, list):
                content += self._format_list(colors) + "\n"
            else:
                content += f"- {colors}\n"
        return content
    
    def _format_typography(self, typography: Dict) -> str:
        """Format typography information."""
        content = ""
        for key, value in typography.items():
            content += f"- **{key.replace('_', ' ').title()}**: {value}\n"
        return content
    
    def _format_layout_system(self, layout: Dict) -> str:
        """Format layout system information."""
        content = ""
        for key, value in layout.items():
            content += f"\n### {key.replace('_', ' ').title()}\n"
            if isinstance(value, dict):
                for k, v in value.items():
                    content += f"- **{k}**: {v}\n"
            elif isinstance(value, list):
                content += self._format_list(value) + "\n"
            else:
                content += f"{value}\n"
        return content
    
    def _format_layout(self, layout: Dict) -> str:
        """Format layout structure."""
        content = ""
        for section, details in layout.items():
            content += f"\n#### {section.title()}\n"
            if isinstance(details, dict):
                for key, value in details.items():
                    if isinstance(value, list):
                        content += f"- **{key}**: {', '.join(value)}\n"
                    else:
                        content += f"- **{key}**: {value}\n"
            else:
                content += f"{details}\n"
        return content
    
    def _format_common_elements(self, elements: Dict) -> str:
        """Format common elements."""
        content = ""
        for element, description in elements.items():
            content += f"\n### {element.title()}\n{description}\n"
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
