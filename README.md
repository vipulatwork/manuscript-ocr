# manuscript-ocr

A pipeline for digitizing and editing typewritten or handwritten manuscripts using the Claude API.

This project takes a position: **"no AI" policies in publishing apply a blunt instrument to a spectrum.** OCR has been uncontroversial for decades. So has spell-check. So has grammar correction. The line between "tool" and "AI" is not a cliff edge — it is a gradient. This pipeline makes that gradient explicit, giving writers conscious control over how much AI touches their work at each stage.

---

## The Gradient

| Level | Script | What it does | AI involvement |
|-------|--------|-------------|----------------|
| 1 | `ocr_with_claude.py` | Digitizes typewritten or handwritten pages from images | Low — transcription only, content is entirely the author's |
| 2 | `correct_with_claude.py` | Fixes OCR errors, spelling, and punctuation | Low — mechanical correction, shows tracked changes |
| 3 | `suggest_with_claude.py` | Clarity suggestions, author accepts/rejects each one | Medium — suggestions only, author decides |
| 4 | `rewrite_with_claude.py` | Rewrites the text, explains every choice made | High — AI makes creative decisions, original preserved for comparison |

The pipeline is designed to be used one level at a time, with full visibility into what changed and why at each step. You are never required to go further than you want to.

---

## Origin

This project was built out of necessity. After an accident in 2024 caused opto-neurological damage, using a computer screen became difficult. Writing continued on a typewriter and in notebooks by hand — free of digital noise, screens, and algorithms. Recovery was slow. The typewriter produced pages. The pages needed to get back into a digital format without manual retyping.

Level 1 solved that problem. Levels 2 and beyond grew from there.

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


### Level 3 — Clarity Suggestions

Review clarity suggestions one by one, accepting or rejecting each:

```bash
uv run --env-file .env python suggest_with_claude.py corrected.txt --output revised.txt
```

Or skip the interactive review and accept all:

```bash
uv run --env-file .env python suggest_with_claude.py corrected.txt --non-interactive --output revised.txt
```

Options:
```
--output file.txt    Save revised text
--non-interactive    Accept all suggestions automatically
```

### Level 4 — Generative Rewrite

Rewrite the text with full editorial notes explaining every significant choice:

```bash
uv run --env-file .env python rewrite_with_claude.py manuscript.txt --original
```

With a specific style or instructions:

```bash
uv run --env-file .env python rewrite_with_claude.py manuscript.txt --style terse
uv run --env-file .env python rewrite_with_claude.py manuscript.txt --instructions "make the opening more urgent"
```

Save rewrite and notes separately:

```bash
uv run --env-file .env python rewrite_with_claude.py manuscript.txt \
  --output rewritten.txt --notes editorial_notes.txt
```

Options:
```
--style faithful     Stay close to the original voice (default)
--style terse        Cut ruthlessly, favor short sentences
--style lyrical      Elevate the language, lean into rhythm
--instructions       Additional rewrite instructions from the author
--output file.txt    Save rewritten text
--notes file.txt     Save editorial notes
--original           Print original alongside rewrite for comparison
```

Notes are categorized into **choices** (what was changed), **preserved** (what was kept and why), and **cautions** (where the AI's instincts may differ from the author's).

---

## Scope of each level

### What Level 1 will and won't do

Level 1 reads the image and transcribes what it sees. It will:
- Extract all visible text, preserving layout and line breaks
- Transcribe strikethrough text marked with `~~` (author's own edits)
- Handle typewritten, handwritten, and printed pages

It will not:
- Correct any errors — what's on the page is what you get
- Make any judgment about the content
- Change a single word

The content at the end of Level 1 is entirely the author's.

### What Level 2 will and won't change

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

### What Level 3 will and won't suggest

Level 3 looks for sentences that could be simpler or cleaner. It will flag:
- Wordy or redundant phrasing
- Sentences that are hard to follow due to length or structure
- Vague language where something more precise would be clearer

It will not suggest changes to:
- The author's voice, tone, or personality
- Word choices that feel intentional or distinctive
- Stylistic punctuation used for rhythm or effect
- Author edits marked with ~~strikethrough~~

Every suggestion is presented individually. The author accepts or rejects each one. Nothing is applied silently.

### What Level 4 will and won't do

Level 4 rewrites the text. It will:
- Make creative decisions about structure, rhythm, and word choice
- Produce a complete alternative version of the text
- Explain every significant choice it made and why
- Flag where its instincts may differ from the author's

It will not:
- Discard the original — it is always preserved alongside the rewrite
- Change the tense or point of view
- Include text the author has marked as deleted with ~~strikethrough~~
- Hide what it did — the editorial notes are mandatory output

At Level 4, the AI is a co-author, not a tool. Use accordingly.

---

## On the "no AI" conversation

The tools writers have always used have been evolving. The fountain pen replaced the chisel. Word processors replaced the typewriter. Spell-check and grammar correction followed. Each was a tool, not a ghostwriter.

The question worth asking is not *is AI involved* but *where on the spectrum, and who is in control.* This pipeline is an attempt to make that question answerable — one level at a time.

---

## License

MIT
