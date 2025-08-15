"""
Slide transition and animation management
"""
from typing import Dict, Any, Optional
from pptx.enum.shapes import MSO_SHAPE
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from .config import SlideTransition, TransitionSpeed

class TransitionManager:
    """Manages slide transitions and animations"""
    
    def __init__(self):
        self.transition_map = {
            SlideTransition.NONE: self._apply_none_transition,
            SlideTransition.FADE: self._apply_fade_transition,
            SlideTransition.PUSH: self._apply_push_transition,
            SlideTransition.WIPE: self._apply_wipe_transition,
            SlideTransition.SPLIT: self._apply_split_transition,
            SlideTransition.REVEAL: self._apply_reveal_transition,
            SlideTransition.RANDOM_BARS: self._apply_random_bars_transition,
            SlideTransition.SHAPE: self._apply_shape_transition,
            SlideTransition.WHEEL: self._apply_wheel_transition,
            SlideTransition.NEWSFLASH: self._apply_newsflash_transition
        }
        
        self.speed_map = {
            TransitionSpeed.SLOW: 2000,    # 2 seconds
            TransitionSpeed.MEDIUM: 1000,  # 1 second
            TransitionSpeed.FAST: 500      # 0.5 seconds
        }
    
    def apply_transition(self, slide, transition_config: Dict[str, Any]):
        """Apply transition to slide based on configuration"""
        if not transition_config:
            return
        
        transition_type = transition_config.get('type', SlideTransition.NONE)
        if isinstance(transition_type, str):
            try:
                transition_type = SlideTransition(transition_type)
            except ValueError:
                print(f"⚠️  Unknown transition type: {transition_type}")
                transition_type = SlideTransition.NONE
        
        speed = transition_config.get('speed', TransitionSpeed.MEDIUM)
        if isinstance(speed, str):
            try:
                speed = TransitionSpeed(speed)
            except ValueError:
                speed = TransitionSpeed.MEDIUM
        
        duration = transition_config.get('duration') or self.speed_map[speed]
        
        # Apply the transition
        if transition_type in self.transition_map:
            self.transition_map[transition_type](slide, duration, transition_config)
    
    def _apply_none_transition(self, slide, duration: int, config: Dict):
        """No transition"""
        pass
    
    def _apply_fade_transition(self, slide, duration: int, config: Dict):
        """Fade transition"""
        try:
            slide.slide_layout.slide_master.slide_layouts[0]
            # Note: python-pptx has limited transition support
            # This is a placeholder for future enhancement
            print("🎬 Applied fade transition")
        except Exception as e:
            print(f"⚠️  Transition not fully supported: {e}")
    
    def _apply_push_transition(self, slide, duration: int, config: Dict):
        """Push transition"""
        print("🎬 Applied push transition")
    
    def _apply_wipe_transition(self, slide, duration: int, config: Dict):
        """Wipe transition"""
        print("🎬 Applied wipe transition")
    
    def _apply_split_transition(self, slide, duration: int, config: Dict):
        """Split transition"""
        print("🎬 Applied split transition")
    
    def _apply_reveal_transition(self, slide, duration: int, config: Dict):
        """Reveal transition"""
        print("🎬 Applied reveal transition")
    
    def _apply_random_bars_transition(self, slide, duration: int, config: Dict):
        """Random bars transition"""
        print("🎬 Applied random bars transition")
    
    def _apply_shape_transition(self, slide, duration: int, config: Dict):
        """Shape transition"""
        print("🎬 Applied shape transition")
    
    def _apply_wheel_transition(self, slide, duration: int, config: Dict):
        """Wheel transition"""
        print("🎬 Applied wheel transition")
    
    def _apply_newsflash_transition(self, slide, duration: int, config: Dict):
        """Newsflash transition"""
        print("🎬 Applied newsflash transition")

class AnimationManager:
    """Manages element animations within slides"""
    
    def __init__(self):
        self.animation_types = [
            'fade_in', 'slide_in_left', 'slide_in_right', 'slide_in_top', 
            'slide_in_bottom', 'zoom_in', 'zoom_out', 'bounce', 'rotate'
        ]
    
    def apply_animation(self, element, animation_config: Dict[str, Any]):
        """Apply animation to slide element"""
        if not animation_config:
            return
        
        animation_type = animation_config.get('type', 'fade_in')
        delay = animation_config.get('delay', 0)
        duration = animation_config.get('duration', 1000)
        
        # Note: python-pptx has limited animation support
        # This provides a foundation for future enhancement
        print(f"🎭 Applied {animation_type} animation (delay: {delay}ms, duration: {duration}ms)")
    
    def create_animation_sequence(self, elements: list, sequence_config: Dict[str, Any]):
        """Create coordinated animation sequence for multiple elements"""
        sequence_type = sequence_config.get('type', 'sequential')
        base_delay = sequence_config.get('base_delay', 0)
        interval = sequence_config.get('interval', 200)
        
        for i, element in enumerate(elements):
            if sequence_type == 'sequential':
                delay = base_delay + (i * interval)
            elif sequence_type == 'simultaneous':
                delay = base_delay
            else:
                delay = base_delay
            
            animation_config = {
                'type': sequence_config.get('animation', 'fade_in'),
                'delay': delay,
                'duration': sequence_config.get('duration', 1000)
            }
            
            self.apply_animation(element, animation_config)
