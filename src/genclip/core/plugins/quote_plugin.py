"""
Quote slide plugin
"""
from typing import Dict, Any
from pptx.slide import Slide
from pptx.util import Inches, Pt
from pptx.enum.text import PP_ALIGN
from .base_plugin import BaseSlidePlugin

class QuoteSlidePlugin(BaseSlidePlugin):
    def get_slide_type(self) -> str:
        return "quote"
    
    def build_slide(self, slide_data: Dict[str, Any]) -> Slide:
        slide_layout = self.presentation.slide_layouts[6]  # Always use blank layout
        slide = self.presentation.slides.add_slide(slide_layout)
        self._apply_slide_styling(slide, slide_data)
        
        if 'quote' in slide_data:
            quote_pos = slide_data['quote'].get('position', {'x': 1, 'y': 2})
            quote_size = slide_data['quote'].get('size', {'width': 8, 'height': 3})
            quote_box = slide.shapes.add_textbox(Inches(quote_pos['x']), Inches(quote_pos['y']), 
                                               Inches(quote_size['width']), Inches(quote_size['height']))
            quote_frame = quote_box.text_frame
            quote_frame.text = f'"{slide_data["quote"]["text"]}"'
            p = quote_frame.paragraphs[0]
            p.font.size = Pt(24)
            p.font.italic = True
            p.alignment = PP_ALIGN.CENTER
            if 'formatting' in slide_data['quote']:
                self.formatter.apply_text_formatting(p, slide_data['quote']['formatting'])
        
        if 'author' in slide_data:
            author_pos = slide_data['author'].get('position', {'x': 1, 'y': 5.5})
            author_size = slide_data['author'].get('size', {'width': 8, 'height': 1})
            author_box = slide.shapes.add_textbox(Inches(author_pos['x']), Inches(author_pos['y']),
                                                Inches(author_size['width']), Inches(author_size['height']))
            author_frame = author_box.text_frame
            author_frame.text = f"— {slide_data['author']['text']}"
            p = author_frame.paragraphs[0]
            p.font.size = Pt(16)
            p.alignment = PP_ALIGN.RIGHT
            if 'formatting' in slide_data['author']:
                self.formatter.apply_text_formatting(p, slide_data['author']['formatting'])
        
        return slide
    
    def get_schema(self) -> Dict[str, Any]:
        return {"type": "object", "properties": {"type": {"const": "quote"}}, "required": ["type"]}
