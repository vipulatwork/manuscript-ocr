# manuscript-ocr

A pipeline for digitizing and editing typewritten or handwritten manuscripts using the Claude API.

--

## The Gradient

| Level | Script | What it does | AI involvement |
|-------|--------|-------------|----------------|
| 1 | `ocr_with_claude.py` | Digitizes typewritten or handwritten pages from images | Low — transcription only, content is entirely the author's |
| 2 | `correct_with_claude.py` | Fixes OCR errors, spelling, and punctuation | Low — mechanical correction, shows tracked changes |
| 3 | *(coming soon)* | Style and clarity suggestions, author accepts/rejects | Medium — suggestions only, author decides |
| 4 | *(coming soon)* | Generative writing from prompts | High — AI authors content |

The pipeline is designed to be used one level at a time, with full visibility into what changed and why at each step. You are never required to go further than you want to.

---


## Requirements

- Python 3.11+
- [uv](https://github.com/astral-sh/uv) (recommended) or pip
- An [Anthropic API key](https://console.anthropic.com)

---

## Setup

```bash
git clone https://github.com/yourname/manuscript-ocr
cd manuscript-ocr

# Install dependencies
uv add anthropic

# Set your API key
cp .env.example .env
# Edit .env and add your key
```

**.env.example:**
```
ANTHROPIC_API_KEY=sk-ant-your-key-here
```

---

## Usage

### Level 1 — OCR

Extract text from a scanned or photographed manuscript page:

```bash
uv run --env-file .env python ocr_with_claude.py page.png
```

Options:
```
--mode plain        Raw text, layout preserved (default)
--mode structured   Organized with headings, tables as markdown
--mode json         Machine-readable JSON with confidence rating
--output file.txt   Save to file instead of printing
```

### Level 2 — Correction

Fix OCR errors, spelling, and punctuation. Shows what changed and why:

```bash
uv run --env-file .env python correct_with_claude.py manuscript.txt --summary
```

Or pipe directly from Level 1:

```bash
uv run --env-file .env python ocr_with_claude.py page.png | \
uv run --env-file .env python correct_with_claude.py - --summary
```

Options:
```
--output file.txt    Save corrected text
--diff changes.diff  Save a unified diff of all changes
--summary            Print a list of every change and its reason
```

---

## What Level 2 will and won't change

Level 2 is deliberately narrow in scope. It will fix:
- OCR misreads (`zwould` → `would`, `fodot` → `foot`)
- Clear misspellings (`gangerous` → `gangrenous`)
- Punctuation errors

It will not touch:
- Grammar or sentence structure (Level 3)
- The author's voice or stylistic choices
- Intentional punctuation used for rhythm
- Author edits marked with ~~strikethrough~~

Every change is logged with a reason. Nothing is hidden.

---

## License

MIT