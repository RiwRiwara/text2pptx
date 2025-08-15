"""
Section slide plugin
"""
from typing import Dict, Any
from pptx.slide import Slide
from .base_plugin import BaseSlidePlugin

class SectionSlidePlugin(BaseSlidePlugin):
    def get_slide_type(self) -> str:
        return "section"
    
    def build_slide(self, slide_data: Dict[str, Any]) -> Slide:
        use_free_positioning = self._has_custom_positioning(slide_data)
        slide_layout = self.presentation.slide_layouts[6 if use_free_positioning else 2]
        slide = self.presentation.slides.add_slide(slide_layout)
        self._apply_slide_styling(slide, slide_data)
        
        if 'title' in slide_data:
            if use_free_positioning and 'position' in slide_data['title']:
                self._add_custom_textbox(slide, slide_data['title'])
            else:
                title = slide.shapes.title
                title.text = slide_data['title']['text']
                if 'formatting' in slide_data['title']:
                    self.formatter.apply_text_formatting(title.text_frame.paragraphs[0], slide_data['title']['formatting'])
        
        if 'subtitle' in slide_data:
            if use_free_positioning and 'position' in slide_data['subtitle']:
                self._add_custom_textbox(slide, slide_data['subtitle'])
            else:
                subtitle = slide.placeholders[1]
                subtitle.text = slide_data['subtitle']['text']
                if 'formatting' in slide_data['subtitle']:
                    self.formatter.apply_text_formatting(subtitle.text_frame.paragraphs[0], slide_data['subtitle']['formatting'])
        
        return slide
    
    def get_schema(self) -> Dict[str, Any]:
        return {"type": "object", "properties": {"type": {"const": "section"}}, "required": ["type"]}
