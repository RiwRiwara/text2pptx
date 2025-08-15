"""
Title slide plugin
"""
from typing import Dict, Any
from pptx.slide import Slide
from pptx.util import Inches

from .base_plugin import BaseSlidePlugin
from ..config import LAYOUT_CONFIG


class TitleSlidePlugin(BaseSlidePlugin):
    """Plugin for title slides"""
    
    def get_slide_type(self) -> str:
        return "title"
    
    def build_slide(self, slide_data: Dict[str, Any]) -> Slide:
        """Build title slide"""
        use_free_positioning = self._has_custom_positioning(slide_data)
        
        if use_free_positioning:
            slide_layout = self.presentation.slide_layouts[6]  # Blank layout
        else:
            slide_layout = self.presentation.slide_layouts[0]  # Title layout
        
        slide = self.presentation.slides.add_slide(slide_layout)
        
        # Apply background and styling
        self._apply_slide_styling(slide, slide_data)
        
        # Add title
        if 'title' in slide_data:
            if use_free_positioning and 'position' in slide_data['title']:
                self._add_custom_textbox(slide, slide_data['title'])
            else:
                title = slide.shapes.title
                title.text = slide_data['title']['text']
                if 'formatting' in slide_data['title']:
                    self.formatter.apply_text_formatting(
                        title.text_frame.paragraphs[0], 
                        slide_data['title']['formatting']
                    )
        
        # Add subtitle
        if 'subtitle' in slide_data:
            if use_free_positioning and 'position' in slide_data['subtitle']:
                self._add_custom_textbox(slide, slide_data['subtitle'])
            else:
                subtitle = slide.placeholders[1]
                subtitle.text = slide_data['subtitle']['text']
                if 'formatting' in slide_data['subtitle']:
                    self.formatter.apply_text_formatting(
                        subtitle.text_frame.paragraphs[0], 
                        slide_data['subtitle']['formatting']
                    )
        
        return slide
    
    def get_schema(self) -> Dict[str, Any]:
        """Return JSON schema for title slides"""
        return {
            "type": "object",
            "properties": {
                "type": {"const": "title"},
                "background": {
                    "type": "object",
                    "oneOf": [
                        {"properties": {"color": {"type": "string"}}},
                        {"properties": {"image": {"type": "string"}}},
                        {"properties": {"gradient": {
                            "type": "object",
                            "properties": {"colors": {"type": "array", "items": {"type": "string"}}}
                        }}}
                    ]
                },
                "transition": {
                    "type": "object",
                    "properties": {
                        "type": {"type": "string", "enum": ["none", "fade", "push", "wipe", "split", "reveal", "random_bars", "shape", "wheel", "newsflash"]},
                        "speed": {"type": "string", "enum": ["slow", "medium", "fast"]},
                        "duration": {"type": "integer"}
                    }
                },
                "title": {
                    "type": "object",
                    "properties": {
                        "text": {"type": "string"},
                        "position": {
                            "type": "object",
                            "properties": {"x": {"type": "number"}, "y": {"type": "number"}}
                        },
                        "size": {
                            "type": "object", 
                            "properties": {"width": {"type": "number"}, "height": {"type": "number"}}
                        },
                        "formatting": {"type": "object"}
                    },
                    "required": ["text"]
                },
                "subtitle": {
                    "type": "object",
                    "properties": {
                        "text": {"type": "string"},
                        "position": {
                            "type": "object",
                            "properties": {"x": {"type": "number"}, "y": {"type": "number"}}
                        },
                        "size": {
                            "type": "object",
                            "properties": {"width": {"type": "number"}, "height": {"type": "number"}}
                        },
                        "formatting": {"type": "object"}
                    },
                    "required": ["text"]
                }
            },
            "required": ["type"]
        }
