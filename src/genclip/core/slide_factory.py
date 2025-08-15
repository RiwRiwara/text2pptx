"""
Scalable slide factory with plugin architecture
"""
from abc import ABC, abstractmethod
from typing import Dict, Any, Optional, Type, List
from pptx import Presentation
from pptx.slide import Slide

from .config import DEFAULT_CONFIG, LAYOUT_CONFIG
from .transitions import TransitionManager, AnimationManager


class SlidePlugin(ABC):
    """Abstract base class for slide type plugins"""
    
    def __init__(self, presentation: Presentation, config: Dict[str, Any] = None):
        self.presentation = presentation
        self.config = config or DEFAULT_CONFIG
        self.transition_manager = TransitionManager()
        self.animation_manager = AnimationManager()
    
    @abstractmethod
    def get_slide_type(self) -> str:
        """Return the slide type this plugin handles"""
        pass
    
    @abstractmethod
    def build_slide(self, slide_data: Dict[str, Any]) -> Slide:
        """Build and return a slide based on the provided data"""
        pass
    
    @abstractmethod
    def get_schema(self) -> Dict[str, Any]:
        """Return JSON schema for this slide type"""
        pass
    
    def apply_slide_effects(self, slide: Slide, slide_data: Dict[str, Any]):
        """Apply transitions and animations to the slide"""
        # Apply slide transition
        if 'transition' in slide_data:
            self.transition_manager.apply_transition(slide, slide_data['transition'])
        
        # Apply element animations
        if 'animations' in slide_data:
            for animation in slide_data['animations']:
                if 'elements' in animation:
                    self.animation_manager.create_animation_sequence(
                        animation['elements'], 
                        animation
                    )


class SlideFactory:
    """Factory for creating slides with plugin architecture"""
    
    def __init__(self, presentation: Presentation, config: Dict[str, Any] = None):
        self.presentation = presentation
        self.config = config or DEFAULT_CONFIG
        self.plugins: Dict[str, SlidePlugin] = {}
        self.transition_manager = TransitionManager()
        
        # Register default plugins
        self._register_default_plugins()
    
    def register_plugin(self, plugin: SlidePlugin):
        """Register a new slide type plugin"""
        slide_type = plugin.get_slide_type()
        self.plugins[slide_type] = plugin
        print(f"📦 Registered plugin for slide type: {slide_type}")
    
    def get_available_types(self) -> List[str]:
        """Get list of available slide types"""
        return list(self.plugins.keys())
    
    def create_slide(self, slide_data: Dict[str, Any]) -> Optional[Slide]:
        """Create a slide using the appropriate plugin"""
        slide_type = slide_data.get('type', 'blank')
        
        if slide_type not in self.plugins:
            print(f"⚠️  Unknown slide type: {slide_type}")
            return None
        
        try:
            plugin = self.plugins[slide_type]
            slide = plugin.build_slide(slide_data)
            
            # Apply effects (transitions, animations)
            plugin.apply_slide_effects(slide, slide_data)
            
            return slide
            
        except Exception as e:
            print(f"❌ Error creating {slide_type} slide: {e}")
            return None
    
    def get_schema_for_type(self, slide_type: str) -> Optional[Dict[str, Any]]:
        """Get JSON schema for a specific slide type"""
        if slide_type in self.plugins:
            return self.plugins[slide_type].get_schema()
        return None
    
    def get_full_schema(self) -> Dict[str, Any]:
        """Get complete JSON schema for all slide types"""
        schema = {
            "presentation": {
                "type": "object",
                "properties": {
                    "title": {"type": "string"},
                    "author": {"type": "string"},
                    "description": {"type": "string"},
                    "config": {
                        "type": "object",
                        "properties": {
                            "slide_size": {"type": "string"},
                            "default_transition": {"type": "string"},
                            "default_font": {"type": "string"}
                        }
                    }
                }
            },
            "slides": {
                "type": "array",
                "items": {
                    "oneOf": []
                }
            }
        }
        
        # Add schema for each plugin
        for slide_type, plugin in self.plugins.items():
            plugin_schema = plugin.get_schema()
            plugin_schema["properties"]["type"] = {"const": slide_type}
            schema["slides"]["items"]["oneOf"].append(plugin_schema)
        
        return schema
    
    def _register_default_plugins(self):
        """Register default slide type plugins"""
        # Import and register default plugins
        from .plugins.title_plugin import TitleSlidePlugin
        from .plugins.content_plugin import ContentSlidePlugin
        from .plugins.blank_plugin import BlankSlidePlugin
        from .plugins.section_plugin import SectionSlidePlugin
        from .plugins.quote_plugin import QuoteSlidePlugin
        from .plugins.chart_plugin import ChartSlidePlugin
        from .plugins.table_plugin import TableSlidePlugin
        from .plugins.shapes_plugin import ShapesSlidePlugin
        from .plugins.advanced_chart_plugin import AdvancedChartSlidePlugin
        from .plugins.media_plugin import MediaSlidePlugin
        
        plugins = [
            TitleSlidePlugin(self.presentation, self.config),
            ContentSlidePlugin(self.presentation, self.config),
            BlankSlidePlugin(self.presentation, self.config),
            SectionSlidePlugin(self.presentation, self.config),
            QuoteSlidePlugin(self.presentation, self.config),
            ChartSlidePlugin(self.presentation, self.config),
            TableSlidePlugin(self.presentation, self.config),
            ShapesSlidePlugin(self.presentation, self.config),
            AdvancedChartSlidePlugin(self.presentation, self.config),
            MediaSlidePlugin(self.presentation, self.config)
        ]
        
        for plugin in plugins:
            self.register_plugin(plugin)


class ExtensibleGenerator:
    """Main generator class with extensible architecture"""
    
    def __init__(self, config: Dict[str, Any] = None):
        self.config = config or DEFAULT_CONFIG
        self.presentation = None
        self.slide_factory = None
    
    def create_presentation(self, presentation_data: Dict[str, Any]) -> Presentation:
        """Create a new presentation"""
        self.presentation = Presentation()
        
        # Apply presentation-level configuration
        if 'config' in presentation_data:
            self.config.update(presentation_data['config'])
        
        # Initialize slide factory with plugins
        self.slide_factory = SlideFactory(self.presentation, self.config)
        
        return self.presentation
    
    def add_custom_plugin(self, plugin: SlidePlugin):
        """Add a custom slide type plugin"""
        if self.slide_factory:
            self.slide_factory.register_plugin(plugin)
    
    def generate_slides(self, slides_data: List[Dict[str, Any]]) -> List[Slide]:
        """Generate all slides from data"""
        if not self.slide_factory:
            raise ValueError("Presentation not initialized. Call create_presentation() first.")
        
        slides = []
        for i, slide_data in enumerate(slides_data):
            print(f"📄 Creating slide {i + 1}: {slide_data.get('type', 'unknown')}")
            slide = self.slide_factory.create_slide(slide_data)
            if slide:
                slides.append(slide)
        
        return slides
    
    def get_available_slide_types(self) -> List[str]:
        """Get list of available slide types"""
        if self.slide_factory:
            return self.slide_factory.get_available_types()
        return []
    
    def export_schema(self) -> Dict[str, Any]:
        """Export complete JSON schema"""
        if self.slide_factory:
            return self.slide_factory.get_full_schema()
        return {}
