"""
Advanced chart plugin with comprehensive chart type support
"""
from typing import Dict, Any
from pptx.slide import Slide
from .base_plugin import BaseSlidePlugin
from ..advanced_formatting import ChartFactory


class AdvancedChartSlidePlugin(BaseSlidePlugin):
    """Plugin for creating advanced charts with full formatting support"""
    
    def get_slide_type(self) -> str:
        return "advanced_chart"
    
    def build_slide(self, slide_data: Dict[str, Any]) -> Slide:
        slide_layout = self.presentation.slide_layouts[6]  # Blank layout
        slide = self.presentation.slides.add_slide(slide_layout)
        self._apply_slide_styling(slide, slide_data)
        
        # Add title if specified
        if 'title' in slide_data:
            self._add_custom_textbox(slide, slide_data['title'], {'x': 1, 'y': 0.5, 'width': 8, 'height': 1})
        
        # Add chart
        if 'chart' in slide_data:
            ChartFactory.create_chart(slide, slide_data['chart'])
        
        return slide
    
    def get_schema(self) -> Dict[str, Any]:
        return {
            "type": "object",
            "properties": {
                "type": {"const": "advanced_chart"},
                "title": {
                    "type": "object",
                    "properties": {
                        "text": {"type": "string"},
                        "position": {"type": "object"},
                        "formatting": {"type": "object"}
                    }
                },
                "chart": {
                    "type": "object",
                    "properties": {
                        "type": {"type": "string"},
                        "position": {"type": "object"},
                        "size": {"type": "object"},
                        "categories": {"type": "array"},
                        "series": {"type": "array"},
                        "formatting": {"type": "object"}
                    },
                    "required": ["type"]
                }
            },
            "required": ["type", "chart"]
        }
