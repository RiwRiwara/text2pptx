# GenClip - AI-Powered Presentation Generator

A powerful Python tool that generates professional PowerPoint presentations from JSON configuration files or AI prompts. Built with Azure AI Foundry integration and a plugin architecture for maximum extensibility.

## Features

### 🌐 Web Interface
- **Project Management**: Create and organize presentation projects with descriptions
- **File Upload System**: Upload documents, images, and data for RAG-enhanced generation
- **Content Preview & Editing**: Generate slide content with AI, then edit before final presentation
- **Real-time Generation**: Watch presentations being created with live status updates
- **User Authentication**: Secure user accounts and project isolation
- **Download Management**: Access and download all generated presentations

### 🤖 AI-Powered Generation
- **Azure OpenAI Integration**: GPT-4 powered content generation
- **RAG Support**: Retrieval-Augmented Generation with uploaded documents
- **Smart Prompts**: Specialized templates for different slide types
- **Content Engine**: Intelligent slide structure and content generation
- **Auto-Schema**: AI-to-JSON conversion with validation

### 🎨 Rich Slide Creation
- **Advanced Slide Types**: Title, content, charts, tables, shapes, media
- **Beautiful Backgrounds**: Gradients, images, patterns, and solid colors
- **Chart Gallery**: Bar, line, pie, scatter, area, and advanced chart types
- **Media Support**: Images, videos, and interactive elements
- **Free Positioning**: Place any element anywhere on the slide

### 🔧 Technical Excellence
- **Plugin Architecture**: Easily extend with custom slide types
- **Slide Transitions**: Fade, push, wipe, split, and many more effects
- **Image Support**: Local files, URLs, and CDN integration
- **Schema Validation**: Robust JSON validation and error correction
- **Database Integration**: PostgreSQL with async SQLAlchemy

## Installation

### Using Poetry (Recommended)

```bash
# Clone the repository
git clone <repository-url>
cd genclip

# Install dependencies
poetry install

# Activate virtual environment
poetry shell
```

### Environment Setup

1. Copy the example environment file:
```bash
cp .env.example .env
```

2. Configure your Azure AI services in `.env`:
```env
# Azure OpenAI
AZURE_OPENAI_ENDPOINT=https://your-resource.openai.azure.com/
AZURE_OPENAI_API_KEY=your-api-key
AZURE_OPENAI_DEPLOYMENT=gpt-4

# Azure Cognitive Search (optional, for RAG)
AZURE_SEARCH_ENDPOINT=https://your-search.search.windows.net
AZURE_SEARCH_API_KEY=your-search-key
AZURE_SEARCH_INDEX=presentations
```

## Quick Start

### Web Interface (Recommended)

```bash
# Start the web application
poetry run uvicorn genclip.web.app:app --host 0.0.0.0 --port 8000 --reload

# Open browser to http://localhost:8000
```

**Features:**
- **Project Management**: Create and organize presentation projects
- **File Upload**: Upload documents, images, and data for RAG-enhanced generation
- **Content Preview & Editing**: Generate slide content with AI, then edit before final presentation
- **Real-time Generation**: Watch presentations being created in real-time
- **Download Management**: Access all generated presentations

### AI-Powered Generation (CLI)

```bash
# Generate from AI prompt
genclip ai "Create a presentation about machine learning basics"

# Specify output file
genclip ai "Q4 financial results" output/q4-results.pptx

# Test AI connections
genclip test-ai
```

### Traditional JSON Generation

```bash
# Generate from JSON file
genclip examples/presentation.json output/demo.pptx

# Validate JSON only
genclip examples/data.json output/slides.pptx --validate
```

## Usage

### Command Line Interface

```bash
# AI Commands
genclip ai "<prompt>"                    # Generate from AI prompt
genclip ai "<prompt>" <output.pptx>      # Specify output file
genclip test-ai                          # Test AI connections

# JSON Commands  
genclip <input.json> <output.pptx>       # Generate from JSON
genclip <input.json> <output.pptx> --validate  # Validate only

# Help
genclip --help                           # Show help
```

### AI Prompt Examples

```bash
# Business presentations
genclip ai "Quarterly business review with financial metrics"
genclip ai "Product roadmap 2024 with timeline and milestones"
genclip ai "Marketing strategy for new product launch"

# Educational content
genclip ai "Introduction to Python programming for beginners"
genclip ai "Climate change causes and solutions"
genclip ai "History of artificial intelligence"

# Technical presentations
genclip ai "Microservices architecture best practices"
genclip ai "Database optimization techniques"
genclip ai "Cybersecurity threats and prevention"
```

## AI Features

### Content Generation
- **Outline Generation**: AI creates presentation structure
- **Slide Content**: Intelligent bullet points and descriptions
- **Chart Data**: Generates relevant data visualizations
- **Style Adaptation**: Matches content to presentation style

### RAG Integration
- **Knowledge Base**: Search relevant information
- **Context-Aware**: Uses retrieved context for better content
- **Source Attribution**: Tracks information sources
- **Hybrid Search**: Combines text and vector search

### Prompt Templates
- **Title Slides**: Engaging titles and subtitles
- **Content Slides**: Structured information presentation
- **Chart Slides**: Data visualization with insights
- **Extensible**: Add custom prompt templates

## JSON Schema

### Basic Structure
```json
{
  "metadata": {
    "title": "Presentation Title",
    "author": "Author Name",
    "subject": "Subject"
  },
  "theme": {
    "primary_color": "#2E86AB",
    "secondary_color": "#A23B72"
  },
  "slides": [
    {
      "type": "title",
      "content": {
        "title": "Main Title",
        "subtitle": "Subtitle"
      }
    }
  ]
}
```

### Advanced Features
- **Free Positioning**: Precise element placement
- **Rich Formatting**: Text styling, hyperlinks, shapes
- **Media Integration**: Images, videos, audio
- **Interactive Elements**: Buttons, forms, animations

## Slide Types

### Core Plugins
- **Title Slide**: Main title and subtitle
- **Content Slide**: Title with bullet points  
- **Chart Slide**: Data visualizations
- **Table Slide**: Structured data tables
- **Quote Slide**: Inspirational quotes
- **Section Slide**: Section dividers
- **Shapes Slide**: Custom shapes and graphics
- **Media Slide**: Images, videos, and media

### Advanced Charts
- Column, Bar, Line, Pie, Scatter, Area
- Bubble, Radar, Treemap, Funnel
- Custom styling and data formatting

## Examples

Check the `examples/` directory:

- `ai_generated_example.json` - AI-generated presentation
- `advanced_features_showcase.json` - All features demo
- `chart_gallery_example.json` - Chart examples
- `beautiful_slides_example.json` - Styling showcase
- `free_positioning_example.json` - Layout examples

## Development

### Project Structure

```
genclip/
├── src/genclip/           # Main package
│   ├── ai/                # AI integration
│   │   ├── azure_client.py    # Azure AI client
│   │   ├── content_engine.py  # Content generation
│   │   ├── prompt_templates/  # AI prompts
│   │   └── schema_generator.py # JSON validation
│   ├── rag/               # RAG system
│   │   ├── vector_store.py    # Vector storage
│   │   ├── embeddings.py      # Embedding service
│   │   └── retrieval.py       # Document retrieval
│   ├── core/              # Core functionality
│   │   ├── plugins/       # Slide type plugins
│   │   └── utils/         # Utilities
│   ├── generator.py       # Main generator
│   └── main.py           # CLI entry point
├── examples/              # Example files
├── output/               # Generated presentations
└── tests/                # Test files
```

### Creating Custom Plugins

```python
from genclip.core.plugins.base_plugin import BaseSlidePlugin

class MyCustomPlugin(BaseSlidePlugin):
    def get_slide_type(self):
        return "my_custom"
    
    def create_slide(self, slide_data):
        # Implementation here
        pass
```

### AI Integration

```python
from genclip.ai import ContentEngine

# Initialize AI engine
engine = ContentEngine()

# Generate presentation
presentation = await engine.generate_full_presentation(
    topic="Machine Learning Basics",
    audience="technical",
    slide_count=8
)
```

## Configuration

### AI Parameters
```env
# Generation settings
AI_MAX_TOKENS=2000
AI_TEMPERATURE=0.7
AI_TOP_P=0.9

# RAG settings
RAG_TOP_K=5
RAG_SIMILARITY_THRESHOLD=0.7
```

### Theme Customization
```json
{
  "theme": {
    "primary_color": "#2E86AB",
    "secondary_color": "#A23B72",
    "accent_color": "#F18F01",
    "background_color": "#FFFFFF",
    "text_color": "#333333"
  }
}
```

## Testing

```bash
# Run all tests
poetry run pytest

# Test AI connections
genclip test-ai

# Validate JSON examples
genclip examples/ai_generated_example.json output/test.pptx --validate
```

## Troubleshooting

### Common Issues

1. **AI Connection Failed**
   - Check `.env` configuration
   - Verify Azure credentials
   - Test with `genclip test-ai`
- `shapes` - AutoShapes, connectors, and freeform shapes
- `advanced_chart` - 20+ chart types with comprehensive formatting
- `media` - Image and video integration
- `chart` - Basic chart slides (legacy support)

## Advanced Features

### 🎨 **Rich Text Formatting**
- Multiple paragraphs with individual formatting
- Text runs with different styles (bold, italic, underline)
- Hyperlinks and color formatting
- Advanced text alignment and spacing

### 📊 **Comprehensive Charts**
- Column, Bar, Line, Area, Pie charts
- Scatter plots, Bubble charts, Radar charts
- Stacked and 100% stacked variants
- Legend positioning and data labels
- Custom colors and formatting

### 🔷 **Advanced Shapes**
- 15+ AutoShape types (rectangles, stars, arrows, callouts)
- Connectors (straight, elbow, curved)
- Freeform shapes from custom points
- Gradient and pattern fills
- Custom line styles and shadows

### 📋 **Tables**
- Dynamic row/column sizing
- Cell-level formatting and colors
- Custom column widths and row heights
- Rich text in table cells

### 🖼️ **Media Integration**
- Local and URL-based images
- Video placeholders
- Advanced image positioning and formatting
- Background images and gradients

## JSON Schema

See `examples/` directory for sample JSON files demonstrating all features.
