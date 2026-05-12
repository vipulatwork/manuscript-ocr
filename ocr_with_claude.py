#!/usr/bin/env python3
"""
OCR with Claude API
Extracts text from images using Claude's vision capabilities.

Usage:
    python ocr_with_claude.py image.png
    python ocr_with_claude.py image.jpg --output result.txt
    python ocr_with_claude.py image.png --mode structured
"""

import anthropic
import base64
import argparse
import sys
from pathlib import Path


SUPPORTED_FORMATS = {".jpg", ".jpeg", ".png", ".gif", ".webp"}

OCR_MODES = {
    "plain": "Extract all text from this image exactly as it appears. Return only the extracted text, preserving line breaks and layout as much as possible.",
    "structured": (
        "Extract all text from this image. Then organize it into structured sections "
        "with clear headings. Preserve tables as markdown tables if present. "
        "Return only the organized text."
    ),
    "json": (
        "Extract all text from this image and return it as a JSON object with these fields: "
        '{"raw_text": "<all text verbatim>", "lines": ["<line1>", "<line2>", ...], '
        '"detected_language": "<language>", "confidence": "<high|medium|low>"}. '
        "Return only valid JSON, no other text."
    ),
}


def load_image(image_path: Path) -> tuple[str, str]:
    """Load an image file and return (base64_data, media_type)."""
    suffix = image_path.suffix.lower()
    if suffix not in SUPPORTED_FORMATS:
        raise ValueError(
            f"Unsupported format '{suffix}'. Supported: {', '.join(SUPPORTED_FORMATS)}"
        )

    media_type_map = {
        ".jpg": "image/jpeg",
        ".jpeg": "image/jpeg",
        ".png": "image/png",
        ".gif": "image/gif",
        ".webp": "image/webp",
    }
    media_type = media_type_map[suffix]

    with open(image_path, "rb") as f:
        image_data = base64.standard_b64encode(f.read()).decode("utf-8")

    return image_data, media_type


def run_ocr(image_path: Path, mode: str = "plain") -> str:
    """Send the image to Claude and return the extracted text."""
    client = anthropic.Anthropic()  # uses ANTHROPIC_API_KEY env var

    image_data, media_type = load_image(image_path)
    prompt = OCR_MODES[mode]

    message = client.messages.create(
        model="claude-opus-4-5",
        max_tokens=4096,
        messages=[
            {
                "role": "user",
                "content": [
                    {
                        "type": "image",
                        "source": {
                            "type": "base64",
                            "media_type": media_type,
                            "data": image_data,
                        },
                    },
                    {
                        "type": "text",
                        "text": prompt,
                    },
                ],
            }
        ],
    )

    return message.content[0].text


def main():
    parser = argparse.ArgumentParser(
        description="Extract text from images using Claude API (OCR)"
    )
    parser.add_argument("image", help="Path to the image file")
    parser.add_argument(
        "--mode",
        choices=list(OCR_MODES.keys()),
        default="plain",
        help=(
            "OCR mode: 'plain' (raw text), 'structured' (organized with headings), "
            "'json' (machine-readable JSON). Default: plain"
        ),
    )
    parser.add_argument(
        "--output", "-o", help="Save extracted text to this file (default: print to stdout)"
    )
    args = parser.parse_args()

    image_path = Path(args.image)
    if not image_path.exists():
        print(f"Error: File not found: {image_path}", file=sys.stderr)
        sys.exit(1)

    print(f"Running OCR on: {image_path} (mode: {args.mode})", file=sys.stderr)

    extracted_text = run_ocr(image_path, mode=args.mode)

    if args.output:
        output_path = Path(args.output)
        output_path.write_text(extracted_text, encoding="utf-8")
        print(f"Saved to: {output_path}", file=sys.stderr)
    else:
        print(extracted_text)


if __name__ == "__main__":
    main()