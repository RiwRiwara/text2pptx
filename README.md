# GenClip - JSON PowerPoint Slide Generator

Enhanced JSON PowerPoint Slide Generator with scalable architecture, plugin system, and transition support.

## Features

✨ **Plugin Architecture** - Extensible slide type system  
🎬 **Slide Transitions** - Fade, push, wipe, split, and more  
🖼️ **Image Support** - Backgrounds and CDN/URL images  
🎨 **Beautiful Backgrounds** - Gradient and custom styling  
📍 **Free Positioning** - Precise component placement  
🔧 **Configurable** - Customizable defaults and settings  

## Installation

```bash
# Install Poetry (if not already installed)
curl -sSL https://install.python-poetry.org | python3 -

# Install dependencies
poetry install

# Activate virtual environment
poetry shell
```

## Usage

### Command Line Interface

```bash
# Generate presentation
genclip examples/presentation.json output/demo.pptx

# Validate JSON only
genclip examples/presentation.json output/demo.pptx --validate
```

### Python API

```python
from genclip import JSONSlideGeneratorV2

# Create generator
generator = JSONSlideGeneratorV2()

# Generate from JSON file
generator.generate_from_json("examples/presentation.json", "output/demo.pptx")
```

## Project Structure

```
genclip/
├── src/genclip/           # Source code
│   ├── core/              # Core functionality
│   │   ├── plugins/       # Slide type plugins
│   │   ├── slide_factory.py
│   │   └── config.py
│   ├── generator.py       # Main generator class
│   └── main.py           # CLI entry point
├── examples/             # Sample JSON files
├── output/              # Generated presentations
└── pyproject.toml       # Poetry configuration
```

## Development

```bash
# Run tests
poetry run pytest

# Format code
poetry run black src/

# Lint code
poetry run flake8 src/
```

## Available Slide Types

### Basic Slide Types
- `title` - Title slides with customizable layouts
- `content` - Content slides with bullet points and rich text
- `section` - Section divider slides
- `quote` - Quote slides with attribution
- `blank` - Blank slides for custom content

### Advanced Slide Types
- `table` - Fully formatted tables with cell styling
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
