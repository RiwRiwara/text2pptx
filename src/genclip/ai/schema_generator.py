"""
AI-to-JSON schema generator and validator
"""
import json
import logging
from typing import Dict, Any, List
from jsonschema import validate, ValidationError

from .exceptions import SchemaValidationError

logger = logging.getLogger(__name__)


class SchemaGenerator:
    """Generate and validate GenClip JSON schemas"""
    
    def __init__(self):
        """Initialize schema generator"""
        self.base_schema = self._get_base_schema()
    
    def validate_presentation_json(self, presentation_data: Dict[str, Any]) -> bool:
        """Validate presentation JSON against schema"""
        try:
            validate(instance=presentation_data, schema=self.base_schema)
            return True
        except ValidationError as e:
            logger.error(f"Schema validation failed: {e}")
            raise SchemaValidationError(f"Invalid presentation schema: {e}")
    
    def fix_common_issues(self, presentation_data: Dict[str, Any]) -> Dict[str, Any]:
        """Fix common JSON schema issues"""
        fixed_data = presentation_data.copy()
        
        # Ensure required top-level structure
        if "presentation" not in fixed_data:
            fixed_data["presentation"] = {
                "title": "Generated Presentation",
                "author": "GenClip AI"
            }
        
        if "slides" not in fixed_data:
            fixed_data["slides"] = []
        
        # Fix slide structure issues
        for i, slide in enumerate(fixed_data["slides"]):
            fixed_data["slides"][i] = self._fix_slide_structure(slide)
        
        return fixed_data
    
    def _fix_slide_structure(self, slide: Dict[str, Any]) -> Dict[str, Any]:
        """Fix common slide structure issues"""
        fixed_slide = slide.copy()
        
        # Ensure slide has type
        if "type" not in fixed_slide:
            fixed_slide["type"] = "content"
        
        # Fix positioning issues
        if "title" in fixed_slide and isinstance(fixed_slide["title"], dict):
            if "position" not in fixed_slide["title"]:
                fixed_slide["title"]["position"] = {"x": 1, "y": 0.5}
        
        # Fix elements structure
        if "elements" in fixed_slide:
            for i, element in enumerate(fixed_slide["elements"]):
                if "position" not in element:
                    element["position"] = {"x": 1, "y": 2}
                if "size" not in element:
                    element["size"] = {"width": 8, "height": 4}
        
        # Add default background if missing
        if "background" not in fixed_slide:
            fixed_slide["background"] = {"color": "#ffffff"}
        
        # Add default transition if missing
        if "transition" not in fixed_slide:
            fixed_slide["transition"] = {"type": "fade", "speed": "medium"}
        
        return fixed_slide
    
    def _get_base_schema(self) -> Dict[str, Any]:
        """Get base JSON schema for presentations"""
        return {
            "type": "object",
            "properties": {
                "presentation": {
                    "type": "object",
                    "properties": {
                        "title": {"type": "string"},
                        "author": {"type": "string"},
                        "description": {"type": "string"},
                        "config": {"type": "object"}
                    },
                    "required": ["title"]
                },
                "slides": {
                    "type": "array",
                    "items": {
                        "type": "object",
                        "properties": {
                            "type": {"type": "string"},
                            "title": {"type": "object"},
                            "elements": {"type": "array"},
                            "background": {"type": "object"},
                            "transition": {"type": "object"}
                        },
                        "required": ["type"]
                    }
                }
            },
            "required": ["presentation", "slides"]
        }
