#!/usr/bin/env python3
"""
Main CLI entry point for GenClip
"""

import sys
import os
import asyncio
from pathlib import Path
from .generator import JSONSlideGeneratorV2
from .ai import ContentEngine
from .ai.config import AIConfig


def main():
    """Main CLI function"""
    if len(sys.argv) < 2:
        print_help()
        sys.exit(1)
    
    command = sys.argv[1]
    
    if command == "ai":
        asyncio.run(handle_ai_command())
    elif command == "test-ai":
        asyncio.run(test_ai_connection())
    elif command in ["--help", "-h", "help"]:
        print_help()
    else:
        # Traditional JSON-based generation
        handle_json_command()

def print_help():
    """Print help information"""
    print("🚀 GenClip - AI-Powered Presentation Generator v2.0")
    print("=" * 55)
    print()
    print("Commands:")
    print("  genclip ai \"<prompt>\"                    - Generate presentation from AI prompt")
    print("  genclip <input.json> <output.pptx>       - Generate from JSON file")
    print("  genclip <input.json> <output.pptx> --validate - Validate JSON only")
    print("  genclip test-ai                          - Test AI service connections")
    print()
    print("AI Examples:")
    print("  genclip ai \"Create a presentation about machine learning basics\"")
    print("  genclip ai \"Q4 financial results presentation for executives\"")
    print("  genclip ai \"Product roadmap 2024 with timeline and milestones\"")
    print()
    print("JSON Examples:")
    print("  genclip examples/presentation.json output/demo.pptx")
    print("  genclip examples/data.json output/slides.pptx --validate")
    print()
    print("Features:")
    print("  🤖 AI-powered content generation with Azure OpenAI")
    print("  📚 RAG (Retrieval-Augmented Generation) support")
    print("  ✨ Plugin architecture for extensibility")
    print("  🎬 Slide transitions and animations")
    print("  🖼️ Advanced shapes, charts, tables, and media")
    print("  📍 Free positioning for all components")
    print()
    print("Project Structure:")
    print("  examples/     - Sample JSON files")
    print("  output/       - Generated presentations")
    print("  src/genclip/  - Source code")

async def handle_ai_command():
    """Handle AI-powered presentation generation"""
    if len(sys.argv) < 3:
        print("❌ Error: Please provide a prompt for AI generation")
        print("Usage: genclip ai \"Your presentation topic here\"")
        sys.exit(1)
    
    prompt = sys.argv[2]
    output_file = sys.argv[3] if len(sys.argv) > 3 else "output/ai_generated.pptx"
    
    try:
        # Check AI configuration
        config_status = AIConfig.validate_config()
        if not config_status["azure_openai"]:
            print("❌ Error: Azure OpenAI not configured")
            print("Please set up your .env file with Azure AI credentials")
            print("See .env.example for required configuration")
            sys.exit(1)
        
        print(f"🤖 Generating presentation from prompt: \"{prompt}\"")
        print("🔧 Initializing AI services...")
        
        # Initialize AI engine
        content_engine = ContentEngine()
        
        # Generate presentation
        presentation_data = await content_engine.generate_full_presentation(
            topic=prompt,
            audience="general",
            style="professional",
            slide_count=5,
            use_rag=config_status["azure_search"]
        )
        
        # Save as JSON first (for debugging)
        json_path = output_file.replace('.pptx', '.json')
        with open(json_path, 'w', encoding='utf-8') as f:
            import json
            json.dump(presentation_data, f, indent=2, ensure_ascii=False)
        
        print(f"💾 Saved JSON to: {json_path}")
        
        # Generate PPTX
        print("🎨 Creating PowerPoint presentation...")
        generator = JSONSlideGeneratorV2()
        result_path = generator.generate_from_json(json_path, output_file)
        
        print(f"✅ AI-generated presentation saved to: {result_path}")
        
    except Exception as e:
        print(f"❌ AI generation failed: {e}")
        sys.exit(1)

async def test_ai_connection():
    """Test AI service connections"""
    print("🔧 Testing AI service connections...")
    
    try:
        from .ai.azure_client import AzureAIClient
        
        client = AzureAIClient()
        results = client.test_connection()
        
        print("\n📊 Connection Test Results:")
        print(f"  Azure OpenAI: {'✅ Connected' if results['openai'] else '❌ Failed'}")
        print(f"  Azure Search: {'✅ Connected' if results['search'] else '❌ Failed'}")
        
        if not any(results.values()):
            print("\n⚠️  No services are connected. Please check your .env configuration.")
            sys.exit(1)
        
    except Exception as e:
        print(f"❌ Connection test failed: {e}")
        sys.exit(1)

def handle_json_command():
    """Handle traditional JSON-based generation"""
    if len(sys.argv) < 3:
        print("❌ Error: Please provide input and output files")
        print("Usage: genclip <input.json> <output.pptx>")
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
