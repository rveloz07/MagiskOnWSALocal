#!/usr/bin/env python3
"""
AI Artwork Generator using Claude API.

Generates ASCII art, SVG art, and creative artwork descriptions
from text prompts using Claude claude-opus-4-6.
"""

import anthropic
import argparse
import os
import sys
from pathlib import Path
from datetime import datetime


ARTWORK_TYPES = ["ascii", "svg", "poem", "description"]

SYSTEM_PROMPT = """You are a master AI artist specializing in multiple forms of digital artwork.
You create original, creative, and visually compelling works based on user prompts.
Always produce complete, ready-to-use artwork without explanation unless asked."""


def build_prompt(theme: str, artwork_type: str, style: str = "") -> str:
    style_suffix = f" in the style of {style}" if style else ""

    prompts = {
        "ascii": (
            f"Create a detailed ASCII art piece depicting: {theme}{style_suffix}.\n"
            "Use a wide variety of ASCII characters to create shading, texture, and depth.\n"
            "Make it at least 30 rows tall and 60 characters wide.\n"
            "Output ONLY the ASCII art, nothing else."
        ),
        "svg": (
            f"Create a complete SVG artwork depicting: {theme}{style_suffix}.\n"
            "Use rich colors, shapes, gradients, and patterns to make it visually striking.\n"
            "The SVG should have viewBox='0 0 800 600' and be self-contained.\n"
            "Output ONLY the SVG XML code, starting with <svg and ending with </svg>."
        ),
        "poem": (
            f"Write a vivid, artistic poem about: {theme}{style_suffix}.\n"
            "Use rich imagery, metaphor, and rhythm to paint a picture with words.\n"
            "Format it as a proper poem with line breaks and stanzas.\n"
            "Output ONLY the poem."
        ),
        "description": (
            f"Write a detailed, evocative artwork description for: {theme}{style_suffix}.\n"
            "Describe colors, composition, lighting, mood, textures, and visual elements\n"
            "as if describing a painting or photograph to someone who cannot see it.\n"
            "Make it 3-5 rich paragraphs. Output ONLY the description."
        ),
    }
    return prompts[artwork_type]


def generate_artwork(
    theme: str,
    artwork_type: str,
    style: str = "",
    stream: bool = True,
) -> str:
    """Generate artwork using Claude claude-opus-4-6 with adaptive thinking."""
    client = anthropic.Anthropic(api_key=os.environ.get("ANTHROPIC_API_KEY"))

    prompt = build_prompt(theme, artwork_type, style)

    print(f"\n[Generating {artwork_type.upper()} artwork for: '{theme}']\n")
    print("-" * 60)

    content = []

    with client.messages.stream(
        model="claude-opus-4-6",
        max_tokens=4096,
        thinking={"type": "adaptive"},
        system=SYSTEM_PROMPT,
        messages=[{"role": "user", "content": prompt}],
    ) as stream_ctx:
        for event in stream_ctx:
            if event.type == "content_block_start":
                if hasattr(event, "content_block") and event.content_block.type == "thinking":
                    print("[Thinking...]\n", end="", flush=True)
            elif event.type == "content_block_delta":
                delta = event.delta
                if delta.type == "text_delta":
                    print(delta.text, end="", flush=True)
                    content.append(delta.text)

        final = stream_ctx.get_final_message()

    print("\n" + "-" * 60)
    print(f"[Tokens used: {final.usage.input_tokens} in / {final.usage.output_tokens} out]")

    return "".join(content)


def save_artwork(content: str, artwork_type: str, theme: str, output_dir: str = ".") -> str:
    """Save the generated artwork to a file."""
    extensions = {
        "ascii": "txt",
        "svg": "svg",
        "poem": "txt",
        "description": "txt",
    }
    ext = extensions[artwork_type]
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    safe_theme = "".join(c if c.isalnum() or c in "-_" else "_" for c in theme[:30])
    filename = f"artwork_{artwork_type}_{safe_theme}_{timestamp}.{ext}"

    output_path = Path(output_dir) / filename
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(content, encoding="utf-8")

    return str(output_path)


def interactive_mode():
    """Run in interactive mode, prompting for input."""
    print("=" * 60)
    print("        AI ARTWORK GENERATOR — powered by Claude")
    print("=" * 60)

    while True:
        print("\nArtwork types: ascii | svg | poem | description")
        artwork_type = input("Type (or 'quit'): ").strip().lower()
        if artwork_type in ("quit", "q", "exit"):
            print("Goodbye!")
            break
        if artwork_type not in ARTWORK_TYPES:
            print(f"Unknown type. Choose from: {', '.join(ARTWORK_TYPES)}")
            continue

        theme = input("Theme/subject: ").strip()
        if not theme:
            print("Please enter a theme.")
            continue

        style = input("Style (optional, e.g. 'Van Gogh', 'cyberpunk'): ").strip()
        save = input("Save to file? [y/N]: ").strip().lower() == "y"

        artwork = generate_artwork(theme, artwork_type, style)

        if save:
            path = save_artwork(artwork, artwork_type, theme)
            print(f"\nSaved to: {path}")


def main():
    parser = argparse.ArgumentParser(
        description="AI Artwork Generator powered by Claude",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python artwork_generator.py                          # interactive mode
  python artwork_generator.py ascii "a dragon"
  python artwork_generator.py svg "sunset over ocean" --style "watercolor"
  python artwork_generator.py poem "loneliness" --save
  python artwork_generator.py description "ancient city" --style "oil painting" --save
        """,
    )
    parser.add_argument(
        "type",
        nargs="?",
        choices=ARTWORK_TYPES,
        help="Type of artwork to generate",
    )
    parser.add_argument(
        "theme",
        nargs="?",
        help="Theme or subject for the artwork",
    )
    parser.add_argument(
        "--style",
        default="",
        help="Artistic style (e.g. 'Van Gogh', 'cyberpunk', 'minimalist')",
    )
    parser.add_argument(
        "--save",
        action="store_true",
        help="Save the generated artwork to a file",
    )
    parser.add_argument(
        "--output-dir",
        default="./generated",
        help="Directory to save artwork (default: ./generated)",
    )

    args = parser.parse_args()

    if not os.environ.get("ANTHROPIC_API_KEY"):
        print("Error: ANTHROPIC_API_KEY environment variable is not set.", file=sys.stderr)
        print("Set it with: export ANTHROPIC_API_KEY='your-key-here'", file=sys.stderr)
        sys.exit(1)

    # Interactive mode if no arguments given
    if not args.type or not args.theme:
        interactive_mode()
        return

    artwork = generate_artwork(args.theme, args.type, args.style)

    if args.save:
        path = save_artwork(artwork, args.type, args.theme, args.output_dir)
        print(f"\nSaved to: {path}")


if __name__ == "__main__":
    main()
