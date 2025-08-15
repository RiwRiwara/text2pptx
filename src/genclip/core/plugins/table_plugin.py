"""
Table slide plugin with comprehensive formatting support
"""
from typing import Dict, Any
from pptx.slide import Slide
from .base_plugin import BaseSlidePlugin
from ..advanced_formatting import TableFactory


class TableSlidePlugin(BaseSlidePlugin):
    """Plugin for creating table slides with advanced formatting"""
    
    def get_slide_type(self) -> str:
        return "table"
    
    def build_slide(self, slide_data: Dict[str, Any]) -> Slide:
        slide_layout = self.presentation.slide_layouts[6]  # Blank layout
        slide = self.presentation.slides.add_slide(slide_layout)
        self._apply_slide_styling(slide, slide_data)
        
        # Add title if specified
        if 'title' in slide_data:
            self._add_custom_textbox(slide, slide_data['title'], {'x': 1, 'y': 0.5, 'width': 8, 'height': 1})
        
        # Add table
        if 'table' in slide_data:
            TableFactory.create_table(slide, slide_data['table'])
        
        return slide
    
    def get_schema(self) -> Dict[str, Any]:
        return {
            "type": "object",
            "properties": {
                "type": {"const": "table"},
                "title": {
                    "type": "object",
                    "properties": {
                        "text": {"type": "string"},
                        "position": {"type": "object"},
                        "formatting": {"type": "object"}
                    }
                },
                "table": {
                    "type": "object",
                    "properties": {
                        "rows": {"type": "integer"},
                        "cols": {"type": "integer"},
                        "position": {"type": "object"},
                        "size": {"type": "object"},
                        "data": {"type": "array"},
                        "formatting": {"type": "object"}
                    },
                    "required": ["rows", "cols"]
                }
            },
            "required": ["type", "table"]
        }
