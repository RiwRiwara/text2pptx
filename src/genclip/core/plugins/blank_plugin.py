"""
Blank slide plugin with custom elements
"""
from typing import Dict, Any
from pptx.slide import Slide
from pptx.util import Inches, Pt
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN

from .base_plugin import BaseSlidePlugin


class BlankSlidePlugin(BaseSlidePlugin):
    """Plugin for blank slides with custom elements"""
    
    def get_slide_type(self) -> str:
        return "blank"
    
    def build_slide(self, slide_data: Dict[str, Any]) -> Slide:
        """Build blank slide with custom elements"""
        slide_layout = self.presentation.slide_layouts[6]  # Always use blank layout
        slide = self.presentation.slides.add_slide(slide_layout)
        
        # Apply background and styling
        self._apply_slide_styling(slide, slide_data)
        
        # Add custom elements
        if 'elements' in slide_data:
            element_factory = ElementFactory(slide, self.formatter, self.image_manager)
            for element in slide_data['elements']:
                element_factory.create_element(element)
        
        return slide
    
    def get_schema(self) -> Dict[str, Any]:
        """Return JSON schema for blank slides"""
        return {
            "type": "object",
            "properties": {
                "type": {"const": "blank"},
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
                        "type": {"type": "string"},
                        "speed": {"type": "string"},
                        "duration": {"type": "integer"}
                    }
                },
                "elements": {
                    "type": "array",
                    "items": {
                        "type": "object",
                        "properties": {
                            "type": {"type": "string", "enum": ["textbox", "shape", "image", "table", "line"]},
                            "position": {
                                "type": "object",
                                "properties": {"x": {"type": "number"}, "y": {"type": "number"}},
                                "required": ["x", "y"]
                            },
                            "size": {
                                "type": "object",
                                "properties": {"width": {"type": "number"}, "height": {"type": "number"}}
                            }
                        },
                        "required": ["type", "position"]
                    }
                }
            },
            "required": ["type"]
        }


class ElementFactory:
    """Factory for creating slide elements"""
    
    def __init__(self, slide: Slide, formatter, image_manager):
        self.slide = slide
        self.formatter = formatter
        self.image_manager = image_manager
        
        self.element_creators = {
            'textbox': self._create_textbox,
            'shape': self._create_shape,
            'image': self._create_image,
            'table': self._create_table,
            'line': self._create_line
        }
    
    def create_element(self, element: Dict[str, Any]):
        """Create element based on type"""
        element_type = element.get('type')
        if element_type in self.element_creators:
            return self.element_creators[element_type](element)
        else:
            print(f"⚠️  Unknown element type: {element_type}")
            return None
    
    def _create_textbox(self, element: Dict[str, Any]):
        """Create textbox element"""
        pos = element['position']
        size = element.get('size', {'width': 4, 'height': 2})
        
        textbox = self.slide.shapes.add_textbox(
            Inches(pos['x']), Inches(pos['y']),
            Inches(size['width']), Inches(size['height'])
        )
        
        text_frame = textbox.text_frame
        text_frame.clear()
        
        # Apply margins if specified
        if 'margin' in element:
            margin = element['margin']
            if 'left' in margin:
                text_frame.margin_left = Inches(margin['left'])
            if 'right' in margin:
                text_frame.margin_right = Inches(margin['right'])
            if 'top' in margin:
                text_frame.margin_top = Inches(margin['top'])
            if 'bottom' in margin:
                text_frame.margin_bottom = Inches(margin['bottom'])
        
        # Add content
        for i, text_item in enumerate(element['content']):
            if i == 0:
                p = text_frame.paragraphs[0]
            else:
                p = text_frame.add_paragraph()
            
            p.text = text_item['text']
            
            if 'formatting' in text_item:
                self.formatter.apply_text_formatting(p, text_item['formatting'])
        
        return textbox
    
    def _create_shape(self, element: Dict[str, Any]):
        """Create shape element"""
        pos = element['position']
        size = element['size']
        
        shape_type_map = {
            'rectangle': MSO_SHAPE.RECTANGLE,
            'oval': MSO_SHAPE.OVAL,
            'rounded_rectangle': MSO_SHAPE.ROUNDED_RECTANGLE,
            'triangle': MSO_SHAPE.ISOSCELES_TRIANGLE
        }
        
        shape_type = shape_type_map.get(element.get('shape_type', 'rectangle'))
        
        shape = self.slide.shapes.add_shape(
            shape_type,
            Inches(pos['x']), Inches(pos['y']),
            Inches(size['width']), Inches(size['height'])
        )
        
        # Apply fill color
        if 'fill_color' in element:
            fill = shape.fill
            fill.solid()
            fill.fore_color.rgb = self.formatter.hex_to_rgb(element['fill_color'])
        
        # Apply border
        if 'border' in element:
            border = element['border']
            if 'color' in border:
                shape.line.color.rgb = self.formatter.hex_to_rgb(border['color'])
            if 'width' in border:
                shape.line.width = Pt(border['width'])
        
        # Add text if specified
        if 'text' in element:
            if shape.has_text_frame:
                text_frame = shape.text_frame
                text_frame.text = element['text']['content']
                
                if 'formatting' in element['text']:
                    self.formatter.apply_text_formatting(
                        text_frame.paragraphs[0], 
                        element['text']['formatting']
                    )
        
        return shape
    
    def _create_image(self, element: Dict[str, Any]):
        """Create image element with CDN/URL support"""
        image_source = element.get('src') or element.get('path') or element.get('url')
        if not image_source:
            print("⚠️  No image source specified (use 'src', 'path', or 'url')")
            return None
        
        # Get image path (local or download from URL)
        image_path = self.image_manager.get_image_path(image_source)
        if not image_path:
            return None
        
        pos = element['position']
        size = element.get('size', {'width': 4, 'height': 3})
        
        try:
            picture = self.slide.shapes.add_picture(
                image_path,
                Inches(pos['x']), Inches(pos['y']),
                Inches(size['width']), Inches(size['height'])
            )
            
            # Apply styling if specified
            if 'border' in element:
                border = element['border']
                if 'color' in border:
                    picture.line.color.rgb = self.formatter.hex_to_rgb(border['color'])
                if 'width' in border:
                    picture.line.width = Pt(border['width'])
            
            # Clean up temp file if downloaded
            self.image_manager.cleanup_temp_file(image_path)
            
            return picture
            
        except Exception as e:
            print(f"⚠️  Failed to add image: {e}")
            self.image_manager.cleanup_temp_file(image_path)
            return None
    
    def _create_table(self, element: Dict[str, Any]):
        """Create table element"""
        pos = element['position']
        rows = len(element['data'])
        cols = len(element['data'][0]) if rows > 0 else 1
        
        table_shape = self.slide.shapes.add_table(
            rows, cols,
            Inches(pos['x']), Inches(pos['y']),
            Inches(element['size']['width']), Inches(element['size']['height'])
        )
        
        table = table_shape.table
        
        # Fill table data
        for i, row_data in enumerate(element['data']):
            for j, cell_data in enumerate(row_data):
                cell = table.cell(i, j)
                cell.text = str(cell_data)
        
        return table_shape
    
    def _create_line(self, element: Dict[str, Any]):
        """Create line element"""
        start = element['start']
        end = element['end']
        
        line = self.slide.shapes.add_connector(
            1,  # Straight line
            Inches(start['x']), Inches(start['y']),
            Inches(end['x']), Inches(end['y'])
        )
        
        # Apply line styling
        if 'color' in element:
            line.line.color.rgb = self.formatter.hex_to_rgb(element['color'])
        if 'width' in element:
            line.line.width = Pt(element['width'])
        
        return line
