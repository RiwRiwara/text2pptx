#!/usr/bin/env python3
"""
Main CLI entry point for GenClip
"""

import sys
import os
from pathlib import Path
from .generator import JSONSlideGeneratorV2


def main():
    """Main CLI function"""
    if len(sys.argv) < 3:
        print("🚀 GenClip - JSON PowerPoint Slide Generator v2.0")
        print("=" * 50)
        print()
        print("Usage:")
        print("  genclip <input.json> <output.pptx>")
        print("  genclip <input.json> <output.pptx> --validate")
        print()
        print("Examples:")
        print("  genclip examples/presentation.json output/demo.pptx")
        print("  genclip examples/data.json output/slides.pptx --validate")
        print()
        print("Features:")
        print("  ✨ Plugin architecture for extensibility")
        print("  🎬 Slide transitions (fade, push, wipe, split, etc.)")
        print("  🖼️ Image backgrounds and CDN/URL image support")
        print("  🎨 Beautiful gradient backgrounds")
        print("  📍 Free positioning for all components")
        print("  🔧 Configurable defaults and settings")
        print()
        print("Project Structure:")
        print("  examples/     - Sample JSON files")
        print("  output/       - Generated presentations")
        print("  src/genclip/  - Source code")
        sys.exit(1)
    
    input_file = sys.argv[1]
    output_file = sys.argv[2]
    validate_only = '--validate' in sys.argv
    
    # Convert to absolute paths
    input_path = Path(input_file).resolve()
    output_path = Path(output_file).resolve()
    
    # Check if input file exists
    if not input_path.exists():
        print(f"❌ Input file not found: {input_file}")
        sys.exit(1)
    
    # Ensure output directory exists
    output_path.parent.mkdir(parents=True, exist_ok=True)
    
    try:
        # Create generator
        generator = JSONSlideGeneratorV2()
        
        if validate_only:
            # Just validate the JSON
            if generator.validate_json(str(input_path)):
                print("✅ JSON validation successful!")
            else:
                print("❌ JSON validation failed!")
                sys.exit(1)
        else:
            # Generate presentation
            result_path = generator.generate_from_json(str(input_path), str(output_path))
            print(f"📂 Saved to: {result_path}")
            
    except KeyboardInterrupt:
        print("\n⏹️  Generation cancelled by user")
        sys.exit(1)
    except Exception as e:
        print(f"❌ Unexpected error: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
