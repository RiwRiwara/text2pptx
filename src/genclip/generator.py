#!/usr/bin/env python3
"""
Enhanced JSON PowerPoint Slide Generator v2.0
Scalable architecture with plugin system and transition support
"""

import json
import os
import sys
from typing import Dict, Any, List, Optional
from pathlib import Path

from .core.slide_factory import ExtensibleGenerator
from .core.config import DEFAULT_CONFIG, SlideTransition, TransitionSpeed


class JSONSlideGeneratorV2:
    """
    Enhanced JSON PowerPoint Slide Generator with scalable architecture
    """
    
    def __init__(self, config: Dict[str, Any] = None):
        """Initialize generator with configuration"""
        self.config = config or DEFAULT_CONFIG.copy()
        self.generator = ExtensibleGenerator(self.config)
        self.presentation = None
        
        print("🚀 JSON PowerPoint Slide Generator v2.0")
        print("========================================")
        print("✨ Features: Scalable architecture, transitions, CDN images, beautiful backgrounds")
    
    def load_json(self, json_file: str) -> Dict[str, Any]:
        """Load and validate JSON presentation data"""
        try:
            with open(json_file, 'r', encoding='utf-8') as f:
                data = json.load(f)
            
            print(f"📖 Loading presentation data from {json_file}")
            return data
            
        except FileNotFoundError:
            raise FileNotFoundError(f"❌ JSON file not found: {json_file}")
        except json.JSONDecodeError as e:
            raise ValueError(f"❌ Invalid JSON format: {e}")
    
    def create_presentation(self, presentation_data: Dict[str, Any]) -> None:
        """Create presentation from JSON data"""
        # Initialize presentation
        self.presentation = self.generator.create_presentation(presentation_data.get('presentation', {}))
        
        # Get available slide types
        available_types = self.generator.get_available_slide_types()
        print(f"🎯 Available slide types: {', '.join(available_types)}")
        
        # Generate slides
        slides_data = presentation_data.get('slides', [])
        if not slides_data:
            raise ValueError("❌ No slides found in JSON data")
        
        slides = self.generator.generate_slides(slides_data)
        
        print(f"✅ Generated {len(slides)} slides successfully")
        return slides
    
    def save_presentation(self, output_file: str) -> str:
        """Save presentation to file"""
        if not self.presentation:
            raise ValueError("❌ No presentation to save. Create presentation first.")
        
        try:
            # Ensure output directory exists
            output_dir = os.path.dirname(output_file)
            if output_dir and not os.path.exists(output_dir):
                os.makedirs(output_dir)
            
            self.presentation.save(output_file)
            
            # Get absolute path for display
            abs_path = os.path.abspath(output_file)
            
            print(f"✅ Presentation saved as '{output_file}'")
            print(f"📁 File location: {abs_path}")
            
            return abs_path
            
        except Exception as e:
            raise RuntimeError(f"❌ Failed to save presentation: {e}")
    
    def generate_from_json(self, json_file: str, output_file: str) -> str:
        """Complete workflow: load JSON, create presentation, save file"""
        try:
            # Load JSON data
            data = self.load_json(json_file)
            
            # Create presentation
            slides = self.create_presentation(data)
            
            # Save presentation
            saved_path = self.save_presentation(output_file)
            
            print(f"📊 Total slides created: {len(slides)}")
            print()
            print("🎉 Success! Your presentation is ready.")
            print(f"📂 Open: {os.path.basename(output_file)}")
            
            return saved_path
            
        except Exception as e:
            print(f"❌ Error: {e}")
            sys.exit(1)
    
    def add_custom_plugin(self, plugin):
        """Add a custom slide type plugin"""
        self.generator.add_custom_plugin(plugin)
        print(f"🔌 Added custom plugin: {plugin.get_slide_type()}")
    
    def export_schema(self, output_file: str = None) -> Dict[str, Any]:
        """Export complete JSON schema"""
        schema = self.generator.export_schema()
        
        if output_file:
            with open(output_file, 'w', encoding='utf-8') as f:
                json.dump(schema, f, indent=2)
            print(f"📋 Schema exported to: {output_file}")
        
        return schema
    
    def validate_json(self, json_file: str) -> bool:
        """Validate JSON against schema (basic validation)"""
        try:
            data = self.load_json(json_file)
            
            # Basic structure validation
            if 'slides' not in data:
                print("⚠️  Warning: No 'slides' array found")
                return False
            
            if not isinstance(data['slides'], list):
                print("⚠️  Warning: 'slides' should be an array")
                return False
            
            # Check slide types
            available_types = self.generator.get_available_slide_types() if self.generator else []
            
            for i, slide in enumerate(data['slides']):
                if 'type' not in slide:
                    print(f"⚠️  Warning: Slide {i+1} missing 'type' field")
                    return False
                
                if available_types and slide['type'] not in available_types:
                    print(f"⚠️  Warning: Slide {i+1} has unknown type '{slide['type']}'")
                    print(f"    Available types: {', '.join(available_types)}")
            
            print("✅ JSON validation passed")
            return True
            
        except Exception as e:
            print(f"❌ Validation error: {e}")
            return False


def main():
    """Command line interface"""
    if len(sys.argv) < 3:
        print("Usage: python json_slide_generator_v2.py <input.json> <output.pptx> [--validate]")
        print()
        print("Examples:")
        print("  python json_slide_generator_v2.py presentation.json output.pptx")
        print("  python json_slide_generator_v2.py data.json slides.pptx --validate")
        sys.exit(1)
    
    input_file = sys.argv[1]
    output_file = sys.argv[2]
    validate_only = '--validate' in sys.argv
    
    # Create generator
    generator = JSONSlideGeneratorV2()
    
    if validate_only:
        # Just validate the JSON
        generator.validate_json(input_file)
    else:
        # Generate presentation
        generator.generate_from_json(input_file, output_file)


if __name__ == "__main__":
    main()
