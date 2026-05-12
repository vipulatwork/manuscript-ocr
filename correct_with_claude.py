#!/usr/bin/env python3
"""
Level 2: Correction with Claude API
Fixes OCR errors, spelling, and punctuation in digitized manuscript text.
Shows tracked changes (before/after) so the author stays in control.

This is Level 2 of a gradient of AI involvement in the writing process:
  Level 1 - OCR:          Digitize text from images (ocr_with_claude.py)
  Level 2 - Correction:   Fix OCR errors, spelling, punctuation (this script)
  Level 3 - Suggestions:  Style and clarity edits (coming soon)
  Level 4 - Generative:   AI-authored content from prompts (coming soon)

Usage:
    # From a text file (e.g. OCR output)
    python correct_with_claude.py manuscript.txt

    # Pipe directly from OCR
    python ocr_with_claude.py image.png | python correct_with_claude.py -

    # Save diff and corrected text separately
    python correct_with_claude.py manuscript.txt --diff changes.diff --output corrected.txt
"""

import anthropic
import argparse
import difflib
import json
import sys
from pathlib import Path


CORRECTION_PROMPT = """You are a manuscript correction assistant. Your job is to fix ONLY:
1. OCR errors — characters misread by optical character recognition (e.g. "zwould" → "would", "fodot" → "foot")
2. Spelling errors — clear misspellings (e.g. "gangerous" → "gangrenous", "hahalf" → "half")
3. Punctuation errors — missing or obviously wrong punctuation

Do NOT change:
- Grammar or sentence structure (that is Level 3)
- The author's voice, style, or word choices
- Intentional stylistic punctuation (e.g. semicolons used for rhythm)
- Words that might be unusual but are correct
- Strikethrough text marked with ~~ ~~ (preserve as-is, these are the author's own edits)

Return ONLY a JSON object in this exact format, no other text:
{
  "corrected_text": "<full corrected text>",
  "changes": [
    {"original": "<original phrase>", "corrected": "<corrected phrase>", "reason": "<brief reason>"},
    ...
  ]
}

If there is nothing to correct, return the text unchanged with an empty changes array.

Here is the text to correct:

"""


def correct_text(raw_text: str) -> tuple[str, list[dict]]:
    """Send text to Claude for correction. Returns (corrected_text, list_of_changes)."""
    client = anthropic.Anthropic()

    message = client.messages.create(
        model="claude-opus-4-5",
        max_tokens=4096,
        messages=[
            {
                "role": "user",
                "content": CORRECTION_PROMPT + raw_text,
            }
        ],
    )

    response_text = message.content[0].text.strip()

    # Strip markdown code fences if present
    if response_text.startswith("```"):
        lines = response_text.splitlines()
        response_text = "\n".join(lines[1:-1])

    result = json.loads(response_text)
    return result["corrected_text"], result.get("changes", [])


def format_diff(original: str, corrected: str) -> str:
    """Generate a human-readable unified diff between original and corrected text."""
    original_lines = original.splitlines(keepends=True)
    corrected_lines = corrected.splitlines(keepends=True)

    diff = difflib.unified_diff(
        original_lines,
        corrected_lines,
        fromfile="original",
        tofile="corrected",
        lineterm="",
    )
    return "\n".join(diff)


def format_changes_summary(changes: list[dict]) -> str:
    """Format the list of changes into a readable summary."""
    if not changes:
        return "No changes made."

    lines = [f"Changes made ({len(changes)} total):", ""]
    for i, change in enumerate(changes, 1):
        lines.append(f"  {i}. \"{change['original']}\" → \"{change['corrected']}\"")
        lines.append(f"     Reason: {change['reason']}")
    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(
        description="Level 2: Fix OCR errors, spelling, and punctuation in manuscript text"
    )
    parser.add_argument(
        "input",
        help="Path to text file, or '-' to read from stdin (e.g. piped from ocr_with_claude.py)",
    )
    parser.add_argument(
        "--output", "-o",
        help="Save corrected text to this file (default: print to stdout)",
    )
    parser.add_argument(
        "--diff", "-d",
        help="Save a unified diff of changes to this file",
    )
    parser.add_argument(
        "--summary", "-s",
        action="store_true",
        help="Print a summary of changes made",
    )
    args = parser.parse_args()

    # Read input
    if args.input == "-":
        raw_text = sys.stdin.read()
    else:
        input_path = Path(args.input)
        if not input_path.exists():
            print(f"Error: File not found: {input_path}", file=sys.stderr)
            sys.exit(1)
        raw_text = input_path.read_text(encoding="utf-8")

    print("Running Level 2 correction...", file=sys.stderr)
    corrected_text, changes = correct_text(raw_text)

    # Output corrected text
    if args.output:
        Path(args.output).write_text(corrected_text, encoding="utf-8")
        print(f"Corrected text saved to: {args.output}", file=sys.stderr)
    else:
        print(corrected_text)

    # Output diff
    if args.diff:
        diff = format_diff(raw_text, corrected_text)
        Path(args.diff).write_text(diff, encoding="utf-8")
        print(f"Diff saved to: {args.diff}", file=sys.stderr)

    # Print changes summary
    if args.summary or (not args.output and not args.diff):
        print("\n" + "─" * 60, file=sys.stderr)
        print(format_changes_summary(changes), file=sys.stderr)


if __name__ == "__main__":
    main()