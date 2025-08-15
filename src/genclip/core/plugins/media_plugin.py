"""
Media slide plugin for images, videos, and multimedia content
"""
from typing import Dict, Any
from pptx.slide import Slide
from pptx.util import Inches
from .base_plugin import BaseSlidePlugin
from ..advanced_formatting import AdvancedFormatter


class MediaSlidePlugin(BaseSlidePlugin):
    """Plugin for creating media-rich slides"""
    
    def get_slide_type(self) -> str:
        return "media"
    
    def build_slide(self, slide_data: Dict[str, Any]) -> Slide:
        slide_layout = self.presentation.slide_layouts[6]  # Blank layout
        slide = self.presentation.slides.add_slide(slide_layout)
        self._apply_slide_styling(slide, slide_data)
        
        # Add title if specified
        if 'title' in slide_data:
            self._add_custom_textbox(slide, slide_data['title'], {'x': 1, 'y': 0.5, 'width': 8, 'height': 1})
        
        # Add media elements
        if 'media' in slide_data:
            for media_config in slide_data['media']:
                media_type = media_config.get('type', 'image')
                
                if media_type == 'image':
                    self._add_image(slide, media_config)
                elif media_type == 'video':
                    self._add_video_placeholder(slide, media_config)
        
        return slide
    
    def _add_image(self, slide: Slide, image_config: Dict[str, Any]):
        """Add image to slide with advanced positioning and formatting"""
        image_path = self.image_manager.get_image_path(image_config['source'])
        if not image_path:
            return
        
        pos = image_config.get('position', {'x': 2, 'y': 2})
        size = image_config.get('size', {'width': 6, 'height': 4})
        
        try:
            picture = slide.shapes.add_picture(
                image_path,
                Inches(pos['x']), Inches(pos['y']),
                Inches(size['width']), Inches(size['height'])
            )
            
            # Apply formatting
            if 'formatting' in image_config:
                AdvancedFormatter.apply_shape_formatting(picture, image_config['formatting'])
            
            # Clean up temp file if downloaded
            self.image_manager.cleanup_temp_file(image_path)
            
        except Exception as e:
            print(f"⚠️  Failed to add image: {e}")
    
    def _add_video_placeholder(self, slide: Slide, video_config: Dict[str, Any]):
        """Add video placeholder (python-pptx has limited video support)"""
        pos = video_config.get('position', {'x': 2, 'y': 2})
        size = video_config.get('size', {'width': 6, 'height': 4})
        
        # Create a placeholder rectangle for video
        from pptx.enum.shapes import MSO_SHAPE
        placeholder = slide.shapes.add_shape(
            MSO_SHAPE.RECTANGLE,
            Inches(pos['x']), Inches(pos['y']),
            Inches(size['width']), Inches(size['height'])
        )
        
        # Style as video placeholder
        placeholder.fill.solid()
        placeholder.fill.fore_color.rgb = AdvancedFormatter.hex_to_rgb('#000000')
        placeholder.line.color.rgb = AdvancedFormatter.hex_to_rgb('#666666')
        
        # Add play button text
        if hasattr(placeholder, 'text_frame'):
            placeholder.text_frame.text = f"▶ Video: {video_config.get('title', 'Video Content')}"
            placeholder.text_frame.paragraphs[0].font.color.rgb = AdvancedFormatter.hex_to_rgb('#ffffff')
            placeholder.text_frame.paragraphs[0].font.size = Inches(0.3)
    
    def get_schema(self) -> Dict[str, Any]:
        return {
            "type": "object",
            "properties": {
                "type": {"const": "media"},
                "title": {
                    "type": "object",
                    "properties": {
                        "text": {"type": "string"},
                        "position": {"type": "object"},
                        "formatting": {"type": "object"}
                    }
                },
                "media": {
                    "type": "array",
                    "items": {
                        "type": "object",
                        "properties": {
                            "type": {"type": "string", "enum": ["image", "video"]},
                            "source": {"type": "string"},
                            "position": {"type": "object"},
                            "size": {"type": "object"},
                            "formatting": {"type": "object"}
                        },
                        "required": ["type", "source"]
                    }
                }
            },
            "required": ["type"]
        }
