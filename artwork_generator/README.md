# AI Artwork Generator

Generates ASCII art, SVG vector art, poems, and artwork descriptions using Claude.

## Setup

```bash
pip install -r requirements.txt
export ANTHROPIC_API_KEY="your-key-here"
```

## Usage

### Interactive mode
```bash
python artwork_generator.py
```

### Command line
```bash
# ASCII art
python artwork_generator.py ascii "a fire-breathing dragon"

# SVG vector artwork
python artwork_generator.py svg "sunset over the ocean" --style "watercolor"

# Poem
python artwork_generator.py poem "loneliness in a crowded city" --save

# Artwork description
python artwork_generator.py description "ancient Roman forum" --style "oil painting" --save
```

### Options

| Option | Description |
|--------|-------------|
| `--style` | Artistic style (e.g. "Van Gogh", "cyberpunk", "minimalist") |
| `--save` | Save output to file in `./generated/` |
| `--output-dir` | Custom output directory |

## Artwork Types

- **ascii** — ASCII art using text characters (saved as `.txt`)
- **svg** — SVG vector graphics (saved as `.svg`, open in browser)
- **poem** — Creative poem (saved as `.txt`)
- **description** — Vivid artwork description (saved as `.txt`)
