"""
Advanced shapes slide plugin supporting all shape types
"""
from typing import Dict, Any
from pptx.slide import Slide
from .base_plugin import BaseSlidePlugin
from ..advanced_formatting import ShapeFactory


class ShapesSlidePlugin(BaseSlidePlugin):
    """Plugin for creating slides with advanced shapes"""
    
    def get_slide_type(self) -> str:
        return "shapes"
    
    def build_slide(self, slide_data: Dict[str, Any]) -> Slide:
        slide_layout = self.presentation.slide_layouts[6]  # Blank layout
        slide = self.presentation.slides.add_slide(slide_layout)
        self._apply_slide_styling(slide, slide_data)
        
        # Add title if specified
        if 'title' in slide_data:
            self._add_custom_textbox(slide, slide_data['title'], {'x': 1, 'y': 0.5, 'width': 8, 'height': 1})
        
        # Add shapes
        if 'shapes' in slide_data:
            for shape_config in slide_data['shapes']:
                shape_type = shape_config.get('shape_type', 'autoshape')
                
                if shape_type == 'autoshape':
                    ShapeFactory.create_autoshape(slide, shape_config)
                elif shape_type == 'connector':
                    ShapeFactory.create_connector(slide, shape_config)
                elif shape_type == 'freeform':
                    ShapeFactory.create_freeform(slide, shape_config)
        
        return slide
    
    def get_schema(self) -> Dict[str, Any]:
        return {
            "type": "object",
            "properties": {
                "type": {"const": "shapes"},
                "title": {
                    "type": "object",
                    "properties": {
                        "text": {"type": "string"},
                        "position": {"type": "object"},
                        "formatting": {"type": "object"}
                    }
                },
                "shapes": {
                    "type": "array",
                    "items": {
                        "type": "object",
                        "properties": {
                            "shape_type": {"type": "string", "enum": ["autoshape", "connector", "freeform"]},
                            "type": {"type": "string"},
                            "position": {"type": "object"},
                            "size": {"type": "object"},
                            "formatting": {"type": "object"},
                            "text": {"type": ["string", "object"]}
                        }
                    }
                }
            },
            "required": ["type"]
        }
