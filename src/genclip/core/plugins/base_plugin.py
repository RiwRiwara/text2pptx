"""
Base plugin utilities and shared functionality
"""
from abc import ABC, abstractmethod
from typing import Dict, Any, Optional
from pptx import Presentation
from pptx.slide import Slide
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN

from ..slide_factory import SlidePlugin
from ..config import LAYOUT_CONFIG
from ..advanced_formatting import AdvancedFormatter


class BaseSlidePlugin(SlidePlugin):
    """Base implementation with common functionality"""
    
    def __init__(self, presentation: Presentation, config: Dict[str, Any] = None):
        super().__init__(presentation, config)
        self.formatter = SlideFormatter()
        self.image_manager = ImageManager()
    
    def _has_custom_positioning(self, slide_data: Dict[str, Any]) -> bool:
        """Check if slide uses custom positioning"""
        for key in ['title', 'subtitle', 'content', 'elements']:
            if key in slide_data and isinstance(slide_data[key], dict):
                if 'position' in slide_data[key]:
                    return True
            elif key in slide_data and isinstance(slide_data[key], list):
                for item in slide_data[key]:
                    if isinstance(item, dict) and 'position' in item:
                        return True
        return False
    
    def _apply_slide_styling(self, slide: Slide, slide_data: Dict[str, Any]):
        """Apply background and styling to slide"""
        if 'background' in slide_data:
            self.formatter.apply_slide_background(slide, slide_data['background'])
        else:
            # Apply default beautiful styling
            default_background = self.config.get('default_background', {
                'gradient': {'colors': ['#f8f9fa', '#e9ecef']}
            })
            self.formatter.apply_slide_background(slide, default_background)
    
    def _add_custom_textbox(self, slide: Slide, text_config: Dict[str, Any], default_pos: Dict[str, float] = None):
        """Add a custom positioned textbox"""
        pos = text_config.get('position', default_pos or {'x': 1, 'y': 1})
        size = text_config.get('size', {'width': 8, 'height': 1})
        
        textbox = slide.shapes.add_textbox(
            Inches(pos['x']), Inches(pos['y']),
            Inches(size['width']), Inches(size['height'])
        )
        
        text_frame = textbox.text_frame
        text_frame.text = text_config['text']
        
        if 'formatting' in text_config:
            if isinstance(text_config['formatting'], dict) and 'paragraphs' in text_config['formatting']:
                # Use advanced text formatting
                AdvancedFormatter.apply_advanced_text_formatting(text_frame, text_config['formatting'])
            else:
                # Use simple formatting
                self.formatter.apply_text_formatting(
                    text_frame.paragraphs[0], 
                    text_config['formatting']
                )
        
        return textbox


class SlideFormatter:
    """Enhanced formatting utilities"""
    
    @staticmethod
    def hex_to_rgb(hex_color: str) -> RGBColor:
        """Convert hex color to RGBColor object"""
        if hex_color.startswith('#'):
            hex_color = hex_color[1:]
        return RGBColor(
            int(hex_color[0:2], 16),
            int(hex_color[2:4], 16),
            int(hex_color[4:6], 16)
        )
    
    @staticmethod
    def get_alignment(align_str: str) -> PP_ALIGN:
        """Convert string alignment to PP_ALIGN enum"""
        alignments = {
            'left': PP_ALIGN.LEFT,
            'center': PP_ALIGN.CENTER,
            'right': PP_ALIGN.RIGHT,
            'justify': PP_ALIGN.JUSTIFY
        }
        return alignments.get(align_str.lower(), PP_ALIGN.LEFT)
    
    @staticmethod
    def apply_text_formatting(paragraph, formatting: Dict):
        """Apply comprehensive formatting to text paragraph"""
        if 'font_size' in formatting:
            paragraph.font.size = Pt(formatting['font_size'])
        if 'font_name' in formatting:
            paragraph.font.name = formatting['font_name']
        if 'bold' in formatting:
            paragraph.font.bold = formatting['bold']
        if 'italic' in formatting:
            paragraph.font.italic = formatting['italic']
        if 'underline' in formatting:
            paragraph.font.underline = formatting['underline']
        if 'color' in formatting:
            paragraph.font.color.rgb = SlideFormatter.hex_to_rgb(formatting['color'])
        if 'alignment' in formatting:
            paragraph.alignment = SlideFormatter.get_alignment(formatting['alignment'])
        if 'line_spacing' in formatting:
            paragraph.line_spacing = formatting['line_spacing']
    
    @staticmethod
    def apply_slide_background(slide, background_config: Dict):
        """Apply background to slide (color, gradient, or image)"""
        if 'color' in background_config:
            # Solid color background
            background = slide.background
            fill = background.fill
            fill.solid()
            fill.fore_color.rgb = SlideFormatter.hex_to_rgb(background_config['color'])
        
        elif 'image' in background_config:
            # Image background
            image_path = ImageManager.get_image_path(background_config['image'])
            if image_path:
                try:
                    # Add image as background
                    slide.shapes.add_picture(
                        image_path, 
                        Inches(0), Inches(0),
                        Inches(10), Inches(7.5)  # Full slide dimensions
                    )
                    
                    # Move to back
                    slide.shapes._spTree.remove(slide.shapes._spTree[-1])
                    slide.shapes._spTree.insert(2, slide.shapes._spTree[-1])
                    
                    # Clean up temp file if downloaded
                    ImageManager.cleanup_temp_file(image_path)
                        
                except Exception as e:
                    print(f"⚠️  Failed to set background image: {e}")
        
        elif 'gradient' in background_config:
            # Gradient background (basic implementation)
            background = slide.background
            fill = background.fill
            fill.gradient()
            gradient = fill.gradient_stops
            
            colors = background_config['gradient'].get('colors', ['#ffffff', '#f0f0f0'])
            if len(colors) >= 2:
                gradient[0].color.rgb = SlideFormatter.hex_to_rgb(colors[0])
                gradient[1].color.rgb = SlideFormatter.hex_to_rgb(colors[1])


class ImageManager:
    """Image handling utilities"""
    
    @staticmethod
    def get_image_path(image_source: str) -> Optional[str]:
        """Get image path from local file or URL"""
        import os
        import requests
        import tempfile
        from PIL import Image
        
        if image_source.startswith(('http://', 'https://')):
            return ImageManager.download_image(image_source)
        elif os.path.exists(image_source):
            return image_source
        else:
            print(f"⚠️  Image not found: {image_source}")
            return None
    
    @staticmethod
    def download_image(url: str) -> Optional[str]:
        """Download image from URL and return temporary file path"""
        import requests
        import tempfile
        import os
        from PIL import Image
        
        try:
            response = requests.get(url, stream=True, timeout=30)
            response.raise_for_status()
            
            # Create temporary file
            temp_file = tempfile.NamedTemporaryFile(delete=False, suffix='.jpg')
            
            # Write image data
            for chunk in response.iter_content(chunk_size=8192):
                temp_file.write(chunk)
            
            temp_file.close()
            
            # Verify it's a valid image
            try:
                with Image.open(temp_file.name) as img:
                    img.verify()
                return temp_file.name
            except Exception:
                os.unlink(temp_file.name)
                return None
                
        except Exception as e:
            print(f"⚠️  Failed to download image from {url}: {e}")
            return None
    
    @staticmethod
    def cleanup_temp_file(file_path: str):
        """Clean up temporary downloaded files"""
        import os
        import tempfile
        
        try:
            if file_path and os.path.exists(file_path) and file_path.startswith(tempfile.gettempdir()):
                os.unlink(file_path)
        except Exception:
            pass
