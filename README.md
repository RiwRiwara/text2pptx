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

- `title` - Title slides with customizable layouts
- `content` - Content slides with bullet points
- `section` - Section divider slides
- `quote` - Quote slides with attribution
- `chart` - Chart slides (bar, line, pie, column)
- `blank` - Blank slides for custom content

## JSON Schema

See `examples/` directory for sample JSON files demonstrating all features.
