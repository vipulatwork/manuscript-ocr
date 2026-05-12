#!/usr/bin/env python3
"""
Level 3: Clarity Suggestions with Claude API
Suggests simpler, cleaner sentences. Author accepts or rejects each one.

This is Level 3 of a gradient of AI involvement in the writing process:
  Level 1 - OCR:          Digitize text from images (ocr_with_claude.py)
  Level 2 - Correction:   Fix OCR errors, spelling, punctuation (correct_with_claude.py)
  Level 3 - Suggestions:  Clarity edits, author accepts/rejects (this script)
  Level 4 - Generative:   AI-authored content from prompts (coming soon)

Usage:
    python suggest_with_claude.py manuscript.txt
    python suggest_with_claude.py manuscript.txt --output revised.txt
    python suggest_with_claude.py manuscript.txt --non-interactive --output revised.txt
"""

import anthropic
import argparse
import json
import sys
from pathlib import Path


SUGGESTION_PROMPT = """You are a clarity editor. Your job is to find sentences that could be simpler or cleaner, and suggest improvements.

Focus ONLY on clarity:
- Wordy or redundant phrasing
- Sentences that are hard to follow due to length or structure
- Vague language where something more precise would be clearer

Do NOT suggest changes to:
- The author's voice, tone, or personality
- Word choices that feel intentional or distinctive
- Stylistic punctuation (semicolons for rhythm, fragments for effect)
- Strikethrough text marked with ~~ ~~ (author's own edits, leave as-is)
- Anything that is already clear

Be conservative. A strong suggestion is better than many weak ones. If a sentence is working, leave it alone.

Return ONLY a JSON object in this exact format, no other text:
{
  "suggestions": [
    {
      "original": "<exact original sentence or phrase>",
      "suggested": "<your cleaner version>",
      "reason": "<one sentence explaining what you simplified and why>"
    },
    ...
  ]
}

If there is nothing worth suggesting, return an empty suggestions array.

Here is the text:

"""


def get_suggestions(text: str) -> list[dict]:
    """Send text to Claude and return list of clarity suggestions."""
    client = anthropic.Anthropic()

    message = client.messages.create(
        model="claude-opus-4-5",
        max_tokens=4096,
        messages=[
            {
                "role": "user",
                "content": SUGGESTION_PROMPT + text,
            }
        ],
    )

    response_text = message.content[0].text.strip()

    # Strip markdown code fences if present
    if response_text.startswith("```"):
        lines = response_text.splitlines()
        response_text = "\n".join(lines[1:-1])

    result = json.loads(response_text)
    return result.get("suggestions", [])


def apply_suggestion(text: str, original: str, suggested: str) -> str:
    """Replace the original phrase with the suggested one in the text."""
    if original in text:
        return text.replace(original, suggested, 1)
    # Fallback: try stripped versions in case of minor whitespace differences
    for line in text.splitlines():
        if original.strip() in line:
            return text.replace(original.strip(), suggested.strip(), 1)
    return text


def interactive_review(text: str, suggestions: list[dict]) -> tuple[str, int, int]:
    """Walk through suggestions one by one. Returns (revised_text, accepted, rejected)."""
    accepted = 0
    rejected = 0
    revised = text

    print(f"\n{len(suggestions)} suggestion(s) to review. Press Enter to see each one.\n")
    print("─" * 60)

    for i, s in enumerate(suggestions, 1):
        print(f"\nSuggestion {i} of {len(suggestions)}")
        print(f"\n  ORIGINAL:  {s['original']}")
        print(f"  SUGGESTED: {s['suggested']}")
        print(f"  REASON:    {s['reason']}\n")

        while True:
            choice = input("  Accept? [y]es / [n]o / [q]uit: ").strip().lower()
            if choice in ("y", "yes", ""):
                revised = apply_suggestion(revised, s["original"], s["suggested"])
                accepted += 1
                print("  ✓ Accepted")
                break
            elif choice in ("n", "no"):
                rejected += 1
                print("  ✗ Skipped")
                break
            elif choice in ("q", "quit"):
                print("\nStopping early.")
                return revised, accepted, rejected
            else:
                print("  Please enter y, n, or q.")

        print("─" * 60)

    return revised, accepted, rejected


def non_interactive_review(text: str, suggestions: list[dict]) -> tuple[str, int, int]:
    """Accept all suggestions automatically. For batch/pipe use."""
    revised = text
    for s in suggestions:
        revised = apply_suggestion(revised, s["original"], s["suggested"])
    return revised, len(suggestions), 0


def main():
    parser = argparse.ArgumentParser(
        description="Level 3: Clarity suggestions for manuscript text, accept or reject each one"
    )
    parser.add_argument(
        "input",
        help="Path to text file, or '-' to read from stdin",
    )
    parser.add_argument(
        "--output", "-o",
        help="Save revised text to this file (default: print to stdout)",
    )
    parser.add_argument(
        "--non-interactive",
        action="store_true",
        help="Accept all suggestions automatically (for batch use)",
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

    print("Running Level 3 clarity analysis...", file=sys.stderr)
    suggestions = get_suggestions(text)

    if not suggestions:
        print("No clarity suggestions — text looks good.", file=sys.stderr)
        if args.output:
            Path(args.output).write_text(text, encoding="utf-8")
            print(f"Saved unchanged text to: {args.output}", file=sys.stderr)
        else:
            print(text)
        return

    if args.non_interactive:
        revised, accepted, rejected = non_interactive_review(text, suggestions)
    else:
        revised, accepted, rejected = interactive_review(text, suggestions)

    # Summary
    print(f"\nDone. {accepted} accepted, {rejected} skipped.", file=sys.stderr)

    # Output
    if args.output:
        Path(args.output).write_text(revised, encoding="utf-8")
        print(f"Saved to: {args.output}", file=sys.stderr)
    else:
        print("\n" + "─" * 60)
        print(revised)


if __name__ == "__main__":
    main()