"""
Content slide plugin
"""
from typing import Dict, Any
from pptx.slide import Slide
from pptx.util import Inches

from .base_plugin import BaseSlidePlugin


class ContentSlidePlugin(BaseSlidePlugin):
    """Plugin for content slides with bullet points"""
    
    def get_slide_type(self) -> str:
        return "content"
    
    def build_slide(self, slide_data: Dict[str, Any]) -> Slide:
        """Build content slide"""
        use_free_positioning = self._has_custom_positioning(slide_data)
        
        if use_free_positioning:
            slide_layout = self.presentation.slide_layouts[6]  # Blank layout
        else:
            slide_layout = self.presentation.slide_layouts[1]  # Title and Content layout
        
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
        
        # Add content
        if 'content' in slide_data:
            if use_free_positioning and 'position' in slide_data['content']:
                self._add_custom_content(slide, slide_data['content'])
            else:
                content = slide.placeholders[1]
                text_frame = content.text_frame
                text_frame.clear()
                
                for i, item in enumerate(slide_data['content']['items']):
                    if i == 0:
                        p = text_frame.paragraphs[0]
                    else:
                        p = text_frame.add_paragraph()
                    
                    p.text = item['text']
                    p.level = item.get('level', 0)
                    
                    if 'formatting' in item:
                        self.formatter.apply_text_formatting(p, item['formatting'])
        
        return slide
    
    def _add_custom_content(self, slide: Slide, content_config: Dict[str, Any]):
        """Add custom positioned content"""
        pos = content_config.get('position', {'x': 1, 'y': 2})
        size = content_config.get('size', {'width': 8, 'height': 5})
        
        textbox = slide.shapes.add_textbox(
            Inches(pos['x']), Inches(pos['y']),
            Inches(size['width']), Inches(size['height'])
        )
        
        text_frame = textbox.text_frame
        text_frame.clear()
        
        for i, item in enumerate(content_config['items']):
            if i == 0:
                p = text_frame.paragraphs[0]
            else:
                p = text_frame.add_paragraph()
            
            p.text = item['text']
            p.level = item.get('level', 0)
            
            if 'formatting' in item:
                self.formatter.apply_text_formatting(p, item['formatting'])
        
        return textbox
    
    def get_schema(self) -> Dict[str, Any]:
        """Return JSON schema for content slides"""
        return {
            "type": "object",
            "properties": {
                "type": {"const": "content"},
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
                        "position": {"type": "object"},
                        "size": {"type": "object"},
                        "formatting": {"type": "object"}
                    },
                    "required": ["text"]
                },
                "content": {
                    "type": "object",
                    "properties": {
                        "position": {"type": "object"},
                        "size": {"type": "object"},
                        "items": {
                            "type": "array",
                            "items": {
                                "type": "object",
                                "properties": {
                                    "text": {"type": "string"},
                                    "level": {"type": "integer"},
                                    "formatting": {"type": "object"}
                                },
                                "required": ["text"]
                            }
                        }
                    },
                    "required": ["items"]
                }
            },
            "required": ["type"]
        }
