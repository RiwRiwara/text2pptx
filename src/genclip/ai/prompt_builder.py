"""
Dynamic prompt builder for different slide types
"""
import os
from typing import Dict, Any
from pathlib import Path


class PromptBuilder:
    """Build prompts from templates"""
    
    def __init__(self):
        """Initialize prompt builder"""
        self.template_dir = Path(__file__).parent / "prompt_templates"
        self._templates = {}
        self._load_templates()
    
    def _load_templates(self):
        """Load all prompt templates"""
        template_files = {
            "title": "title_slide.txt",
            "content": "content_slide.txt", 
            "chart": "chart_slide.txt",
            "advanced_chart": "chart_slide.txt",
            "section": "content_slide.txt",
            "quote": "content_slide.txt",
            "table": "content_slide.txt",
            "shapes": "content_slide.txt",
            "media": "content_slide.txt",
            "blank": "content_slide.txt"
        }
        
        for slide_type, filename in template_files.items():
            template_path = self.template_dir / filename
            if template_path.exists():
                with open(template_path, 'r', encoding='utf-8') as f:
                    self._templates[slide_type] = f.read()
    
    def get_template(self, slide_type: str) -> str:
        """Get prompt template for slide type"""
        return self._templates.get(slide_type, self._templates.get("content", ""))
    
    def build_prompt(
        self, 
        slide_type: str, 
        context: Dict[str, Any]
    ) -> str:
        """Build complete prompt from template and context"""
        template = self.get_template(slide_type)
        
        # Fill in template variables
        try:
            return template.format(**context)
        except KeyError as e:
            # Handle missing context variables
            return template.format(**{**self._get_default_context(), **context})
    
    def _get_default_context(self) -> Dict[str, Any]:
        """Get default context values"""
        return {
            "context": "",
            "topic": "Presentation Topic",
            "slide_topic": "Slide Topic", 
            "main_topic": "Main Topic",
            "audience": "general",
            "style": "professional",
            "key_points": "",
            "slide_number": 1,
            "total_slides": 5,
            "tone": "professional",
            "key_message": "",
            "data_points": "",
            "chart_topic": "Data Visualization",
            "data_description": "Sample data",
            "purpose": "Show information",
            "key_insight": "Key finding"
        }
