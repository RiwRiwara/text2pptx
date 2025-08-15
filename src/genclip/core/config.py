"""
Configuration and constants for the JSON Slide Generator
"""
from enum import Enum
from typing import Dict, Any

class SlideTransition(Enum):
    """Available slide transitions"""
    NONE = "none"
    FADE = "fade"
    PUSH = "push"
    WIPE = "wipe"
    SPLIT = "split"
    REVEAL = "reveal"
    RANDOM_BARS = "random_bars"
    SHAPE = "shape"
    WHEEL = "wheel"
    NEWSFLASH = "newsflash"

class TransitionSpeed(Enum):
    """Transition speed options"""
    SLOW = "slow"
    MEDIUM = "medium" 
    FAST = "fast"

class SlideSize(Enum):
    """Standard slide sizes"""
    STANDARD_4_3 = (10, 7.5)  # 4:3 aspect ratio
    WIDESCREEN_16_9 = (13.33, 7.5)  # 16:9 aspect ratio
    CUSTOM = None

# Default configuration
DEFAULT_CONFIG = {
    "slide_size": SlideSize.STANDARD_4_3,
    "default_font": "Calibri",
    "default_font_size": 18,
    "default_transition": SlideTransition.NONE,
    "default_transition_speed": TransitionSpeed.MEDIUM,
    "image_download_timeout": 30,
    "temp_file_cleanup": True,
    "enable_animations": True,
    "default_background": {
        "gradient": {
            "colors": ["#f8f9fa", "#e9ecef"]
        }
    }
}

# Layout configurations for different slide types
LAYOUT_CONFIG = {
    "title": {
        "layout_index": 0,
        "default_positions": {
            "title": {"x": 1, "y": 2, "width": 8, "height": 1.5},
            "subtitle": {"x": 1, "y": 4, "width": 8, "height": 1}
        }
    },
    "content": {
        "layout_index": 1,
        "default_positions": {
            "title": {"x": 1, "y": 0.5, "width": 8, "height": 1},
            "content": {"x": 1, "y": 2, "width": 8, "height": 5}
        }
    },
    "section": {
        "layout_index": 2,
        "default_positions": {
            "title": {"x": 1, "y": 2.5, "width": 8, "height": 1.5},
            "subtitle": {"x": 1, "y": 4.5, "width": 8, "height": 1}
        }
    },
    "blank": {
        "layout_index": 6,
        "default_positions": {}
    }
}
