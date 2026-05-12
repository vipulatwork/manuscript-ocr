#!/usr/bin/env python3
"""
Level 4: Generative Rewrite with Claude API
Rewrites existing manuscript text and explains every significant choice made.

This is Level 4 of a gradient of AI involvement in the writing process:
  Level 1 - OCR:          Digitize text from images (ocr_with_claude.py)
  Level 2 - Correction:   Fix OCR errors, spelling, punctuation (correct_with_claude.py)
  Level 3 - Suggestions:  Clarity edits, author accepts/rejects (suggest_with_claude.py)
  Level 4 - Generative:   AI rewrites the text, explains its choices (this script)

At this level, the content is no longer entirely the author's. The AI is making
creative decisions — restructuring, rewriting, choosing different words and rhythms.
The original is preserved alongside the rewrite so the author can compare and decide
what, if anything, to take from it.

Usage:
    python rewrite_with_claude.py manuscript.txt
    python rewrite_with_claude.py manuscript.txt --style terse
    python rewrite_with_claude.py manuscript.txt --output rewritten.txt --notes notes.txt
    python rewrite_with_claude.py manuscript.txt --instructions "make it more urgent"
"""

import anthropic
import argparse
import json
import sys
from pathlib import Path


STYLES = {
    "faithful": (
        "Stay as close to the original as possible. Only rewrite what is genuinely unclear "
        "or awkward. Preserve the author's voice, rhythm, and word choices wherever you can."
    ),
    "terse": (
        "Cut ruthlessly. Remove anything that doesn't earn its place. Favor short sentences. "
        "Preserve the author's meaning but not their length."
    ),
    "lyrical": (
        "Lean into rhythm and sound. Make the prose sing where it currently walks. "
        "Preserve the author's meaning but elevate the language."
    ),
}

REWRITE_PROMPT = """You are a skilled editor rewriting a passage of manuscript prose.

Style instruction: {style_instruction}

{custom_instructions}

Your rewrite must:
- Preserve the author's core meaning and narrative content
- Stay in the same tense and point of view
- Respect strikethrough text marked with ~~ ~~ (these are the author's own deletions — do not include them in the rewrite)

After rewriting, provide honest notes explaining:
- What significant choices you made and why
- What you changed structurally or stylistically
- What you preserved and why
- Where your instincts may differ from the author's — flag these explicitly

Return ONLY a JSON object in this exact format, no other text:
{{
  "rewrite": "<your full rewritten text>",
  "notes": [
    {{
      "type": "choice",
      "note": "<description of a significant creative choice you made>"
    }},
    {{
      "type": "preserved",
      "note": "<something you deliberately kept and why>"
    }},
    {{
      "type": "caution",
      "note": "<something where your instinct may differ from the author's — flag for their attention>"
    }}
  ],
  "summary": "<one or two sentences summarizing the overall approach you took>"
}}

Here is the text to rewrite:

{text}
"""


def rewrite_text(text: str, style: str, custom_instructions: str) -> dict:
    """Send text to Claude for rewriting. Returns dict with rewrite and notes."""
    client = anthropic.Anthropic()

    style_instruction = STYLES[style]
    custom_block = f"Additional instructions from the author: {custom_instructions}" if custom_instructions else ""

    prompt = REWRITE_PROMPT.format(
        style_instruction=style_instruction,
        custom_instructions=custom_block,
        text=text,
    )

    message = client.messages.create(
        model="claude-opus-4-5",
        max_tokens=8192,
        messages=[
            {
                "role": "user",
                "content": prompt,
            }
        ],
    )

    response_text = message.content[0].text.strip()

    # Strip markdown code fences if present
    if response_text.startswith("```"):
        lines = response_text.splitlines()
        response_text = "\n".join(lines[1:-1])

    return json.loads(response_text)


def format_notes(notes: list[dict], summary: str) -> str:
    """Format editorial notes into a readable report."""
    type_labels = {
        "choice": "CHOICE",
        "preserved": "PRESERVED",
        "caution": "⚠ CAUTION",
    }

    lines = ["EDITORIAL NOTES", "═" * 60, "", f"Summary: {summary}", ""]

    choices = [n for n in notes if n["type"] == "choice"]
    preserved = [n for n in notes if n["type"] == "preserved"]
    cautions = [n for n in notes if n["type"] == "caution"]

    if cautions:
        lines.append("⚠ Items flagged for your attention:")
        for n in cautions:
            lines.append(f"  • {n['note']}")
        lines.append("")

    if choices:
        lines.append("Creative choices made:")
        for n in choices:
            lines.append(f"  • {n['note']}")
        lines.append("")

    if preserved:
        lines.append("Deliberately preserved:")
        for n in preserved:
            lines.append(f"  • {n['note']}")
        lines.append("")

    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(
        description="Level 4: Generative rewrite of manuscript text with editorial notes"
    )
    parser.add_argument(
        "input",
        help="Path to text file, or '-' to read from stdin",
    )
    parser.add_argument(
        "--style",
        choices=list(STYLES.keys()),
        default="faithful",
        help=(
            "Rewrite style: 'faithful' (preserve voice, minimal changes), "
            "'terse' (cut ruthlessly), 'lyrical' (elevate the language). Default: faithful"
        ),
    )
    parser.add_argument(
        "--instructions", "-i",
        default="",
        help="Additional instructions for the rewrite, e.g. 'make it more urgent'",
    )
    parser.add_argument(
        "--output", "-o",
        help="Save rewritten text to this file (default: print to stdout)",
    )
    parser.add_argument(
        "--notes", "-n",
        help="Save editorial notes to this file (default: print to stderr)",
    )
    parser.add_argument(
        "--original",
        action="store_true",
        help="Print the original text alongside the rewrite for comparison",
    )
    args = parser.parse_args()

    # Read input
    if args.input == "-":
        text = sys.stdin.read()
    else:
        input_path = Path(args.input)
        if not input_path.exists():
            print(f"Error: File not found: {input_path}", file=sys.stderr)
            sys.exit(1)
        text = input_path.read_text(encoding="utf-8")

    print(f"Running Level 4 rewrite (style: {args.style})...", file=sys.stderr)
    result = rewrite_text(text, args.style, args.instructions)

    rewrite = result["rewrite"]
    notes_text = format_notes(result.get("notes", []), result.get("summary", ""))

    # Output rewrite
    if args.output:
        Path(args.output).write_text(rewrite, encoding="utf-8")
        print(f"Rewrite saved to: {args.output}", file=sys.stderr)
    else:
        if args.original:
            print("ORIGINAL")
            print("─" * 60)
            print(text)
            print("\nREWRITE")
            print("─" * 60)
        print(rewrite)

    # Output notes
    if args.notes:
        Path(args.notes).write_text(notes_text, encoding="utf-8")
        print(f"Notes saved to: {args.notes}", file=sys.stderr)
    else:
        print("\n" + notes_text, file=sys.stderr)


if __name__ == "__main__":
    main()