# FBA Prep Checklist CLI

A local-first Python CLI that generates formatted FBA prep checklists from ASIN, tracks completion status, and outputs Markdown/JSON for inventory prep. Uses a configurable OpenAI-compatible endpoint (default: Ollama) for product-description enhancement — **no API keys required**.

Built by **Asdale Dynamics, LLC** — beginner-friendly AI tools and practical templates for Amazon FBA sellers.

---

## Why This Tool

Independent Amazon FBA sellers who prep their own inventory face a frustrating problem: Amazon's labeling and packaging requirements vary by product category, and the guidance is scattered across PDFs, forums, and prep services.

- **Memorizing rules** — Experienced sellers remember the basics, but new SKUs or category changes cause costly mistakes.
- **Printed Amazon docs** — PDF guides require cross-referencing and manual transcription of every rule into a checklist.
- **Paying prep services** — $1–3 per unit or $50+/hour adds up quickly, especially for small sellers with tight margins.

This CLI eliminates those pain points. Take an ASIN, get a complete category-specific checklist instantly. Mark steps done. Track progress. Export for your records. Zero recurring cost. Zero API keys. Works offline.

---

## Features

| Feature | What It Does |
|---------|-------------|
| **Category-specific prep rules** | 15+ Amazon categories (Baby, Beauty, Electronics, Grocery, Health, Home, Jewelry, Kitchen, Shoes, Toys, Clothing, Sports, Automotive, Industrial, Books). Each maps to Amazon's actual requirements — poly bags with suffocation warnings for Baby, anti-static bags for electronics, tamper-evident seals for Health, bubble wrap for Kitchen glass, etc. |
| **ASIN-driven generation** | Enter an ASIN and optional details (title, category, condition, quantity). Get a full prep checklist with required/optional steps automatically generated from category rules. |
| **Completion tracking** | Mark individual prep steps as done. Progress persisted to JSON file. Percent-complete shown per item and overall. |
| **Dual output formats** | Human-readable Markdown (table with `[ ]` checkboxes) or machine-friendly JSON (structured for automation or import into other tools). |
| **LLM description enhancement** | Optional product description rewriting via any OpenAI-compatible endpoint — Ollama (default, runs locally), LM Studio, vLLM, etc. **No API keys required.** Works entirely offline when LLM enhancement is not used. |
| **Zero dependencies (offline)** | Pure Python standard library when not using LLM. Optional `httpx` for the OpenAI-compatible endpoint. |
| **Offline-first** | Generate and track checklists without internet. LLM enhancement is entirely optional. |

---

## Installation

```bash
# From PyPI (recommended)
pip install fba-prep-checklist

# Or from source (editable)
git clone https://github.com/asdale-dynamics/fba-prep-checklist-cli
cd fba-prep-checklist-cli
pip install -e .

# With LLM support
pip install fba-prep-checklist[llm]
# or
pip install -e .[llm]
```

**Note on Windows/macOS:** If `pip install -e .` fails with PEP 668 errors, use `pip install -e . --break-system-packages` (Linux/macOS) or run your terminal as Administrator (Windows).

---

## Usage

### Generate a prep checklist (Markdown output)

```bash
fba-prep generate B00XYZ --title "Organic Baby Bottles 8oz 4-Pack" --category baby --output markdown
```

### Generate and save to JSON file

```bash
fba-prep generate B00XYZ --title "My Product" --category home --output json --save checklist.json
```

### Generate with LLM-enhanced description (requires Ollama running locally)

```bash
# Start Ollama first (separate terminal)
# ollama serve

fba-prep generate B00XYZ --title "Organic Baby Bottles 8oz 4-Pack" --category baby --enhance --output markdown
```

### Generate with custom LLM endpoint

```bash
fba-prep generate B00XYZ --title "My Product" --category electronics --enhance \
  --llm-endpoint http://localhost:11434/v1 \
  --llm-model llama3.2
```

### Mark a prep step as complete

```bash
fba-prep complete B00XYZ base-3 --checklist checklist.json
```

### View checklist status (completion progress)

```bash
fba-prep status --checklist checklist.json
```

### Enhance a product description only (output to stdout or file)

```bash
fba-prep enhance B00XYZ --title "My Product" --category home --output stdout
```

```bash
fba-prep enhance B00XYZ --title "My Product" --category home --output file --file description.txt
```

---

## Category Reference

| Category | Common Amazon Aliases | Key Requirements |
|----------|----------------------|------------------|
| **baby** | baby_products, baby_and_nursery | Poly bag with suffocation warning, sealed |
| **beauty** | beauty_and_personal_care | Sealed caps, poly bag if leak risk |
| **electronics** | consumer_electronics, cell_phones, computers | Anti-static bags, screen protection, battery compliance |
| **grocery** | grocery_gourmet_food | Expiration >90 days, factory sealed, liquids in poly bags |
| **health** | health_and_personal_care | Tamper-evident seal, expiration check |
| **home** | home_and_kitchen, home_improvement | Secure loose parts, protect sharp edges |
| **jewelry** | jewelry_and_watches | Individual poly bags, padded envelope |
| **kitchen** | kitchen_and_dining | Bubble wrap glass/ceramic, secure lids |
| **shoes** | shoes_and_handbags | Shoe box or poly bag, stuff toe box |
| **toys** | toys_and_games | Age rating label, choking hazard warning, secure loose pieces |
| **clothing** | apparel, clothing_shoes_jewelry | Poly bag with size label, fold neatly |
| **sports** | sports_and_outdoors, sporting_goods | Inflate/deflate, protect sharp parts |
| **automotive** | automotive_parts | Drain fluids, cap open ports |
| **industrial** | industrial_scientific | Secure moving parts, team lift labels >50 lbs |
| **books** | — | Remove damaged dust jacket, wrap collectibles |

Use `--category` with any of the aliases listed above. If omitted, defaults to `home`.

---

## Configuration

Environment variables (optional):

```bash
export FBA_PREP_LLM_ENDPOINT="http://localhost:11434/v1"
export FBA_PREP_LLM_MODEL="llama3.2"
```

Or pass via CLI flags: `--llm-endpoint`, `--llm-model`.

The tool works immediately with zero configuration — just run `fba-prep generate ASIN --category baby` and it works offline.

---

## Troubleshooting

| Symptom | Likely Cause | Fix |
|---------|-------------|-----|
| `fba-prep: command not found` | Package not installed | Re-run `pip install -e .` or `pip install fba-prep-checklist` |
| LLM enhancement returns no result | Ollama not running, or wrong endpoint/model | Start `ollama serve`, or check `--llm-endpoint` and `--llm-model` flags |
| "Checklist file not found" | File path incorrect or in wrong directory | Use absolute path or `cwd`-relative path. Run `fba-prep status --checklist checklist.json` from the directory containing the file. |
| Unexpected category | Category name not recognized | Use `--category` with exact alias from the table, e.g., `--category baby` not `--category Baby` |
| JSON output looks wrong | Manual editing of the file | Redo `fba-prep generate` — the JSON is generated fresh each time. |

---

## Who This Is For

**Amazon FBA sellers** who:
- Manage 10–200 SKUs and prep inventory themselves or oversee a small team
- Want to avoid guessing at Amazon's labeling/packaging rules
- Are tired of paying $50+/hour for prep services or $1–3 per unit
- Need consistent, category-specific prep steps every time
- Prefer local-first tools that work offline without API keys

**Dylan Asdale** — registered nurse turned AI author and founder of **Asdale Dynamics, LLC** (Indiana, formed Oct 2026). His book *The Massive AI Manual* and hub site [dylanasdale.github.io](https://dylanasdale.github.io) explain AI "like a friend would": plain English, step by step, never condescending.

**Asdale Dynamics, LLC focus:**
- Beginner-friendly AI education, books, and guides
- Practical tools the LLC can publish or sell
- Small-business and author tools: KDP/book publishing, marketing, reselling (eBay/Amazon), bookkeeping
- Accessible life-admin helpers: paperwork organizers, budgeting, low-energy productivity (ADHD-friendly)
- Healthcare-worker AI aids (education only, never medical advice)
- Fun extras: gaming (FFXIV) and chess tools

**Style:** clear, warm, polished, tested, local-first, no secrets or personal data.

---

## Development

```bash
# Install test dependencies
pip install fba-prep-checklist[llm]

# Run tests
pytest -v

# Run all checks
pytest -v && python -m pytest --cov=amazon_fba_checklist
```

### Project structure

```
amazon_fba_checklist/
├── __init__.py              # Package init
├── cli.py                   # CLI entry point (argparse)
├── checklist.py             # Checklist generation, formatting, completion
├── llm.py                   # Ollama/OpenAI-compatible client
├── models.py                # Data classes (FbaItem, Checklist, PrepStep)
├── rules.py                 # Category-specific prep rules (15+ categories)
└── storage.py               # JSON file persistence (single-file or directory mode)

tests/
├── __init__.py
├── test_checklist.py        # Checklist generation & formatting
├── test_cli.py              # CLI command verification
├── test_models.py           # Data model tests
├── test_rules.py            # Category rules & normalization
└── test_storage.py          # JSON persistence tests

README.md                    # This file
LICENSE                      # MIT License
pyproject.toml               # Project metadata
.gitignore                   # Excludes pycache and build artifacts
```

---

## License

**MIT License** — Copyright (c) **2026 Asdale Dynamics, LLC**

Permission is hereby granted, free of charge, to any person obtaining a copy of this software and associated documentation files (the "Software"), to deal in the Software without restriction, including without limitation the rights to use, copy, modify, merge, publish, distribute, sublicense, and/or sell copies of the Software, and to permit persons to whom the Software is furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY, FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM, OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE SOFTWARE.

---

## Output Examples

### Markdown output

```markdown
# FBA Prep Checklist — Shipment: B00XYZ

Created: 2026-12-18T17:12:43.102135+00:00
Updated: 2026-12-18T17:12:51.323933+00:00
Items: 1 | Completion: 0.0%

## ASIN: B00XYZ — Organic Baby Bottles 8oz 4-Pack

- **Category:** baby
- **Condition:** new
- **Quantity:** 1
- **Progress:** 0/5 (0.0%)

### Prep Steps

| # | Step | Required | Done |
|---|------|----------|------|
| 1 | Verify ASIN matches listing — Confirm the physical item matches the ASIN in your shipment plan. | Yes | [ ] |
| 2 | Check item condition — Verify item condition matches listing (New, Used-Like New, Used-Very Good, etc.). | Yes | [ ] |
| 3 | Apply FNSKU label — Cover original barcode with FNSKU label. Label must be scannable and on a flat surface. | Yes | [ ] |
| 4 | Poly bag with suffocation warning — Place item in a transparent poly bag with a suffocation warning printed on the bag or a label. | Yes | [ ] |
| 5 | Seal poly bag — Seal the poly bag completely (tape, heat seal, or self-sealing). | Yes | [ ] |
```

### JSON output

```json
{
  "shipment_id": "B00XYZ",
  "created_at": "2026-12-18T17:12:46.128738+00:00",
  "updated_at": "2026-12-18T17:12:46.129053+00:00",
  "item_count": 1,
  "completion_percent": 0.0,
  "items": {
    "B00XYZ": {
      "asin": "B00XYZ",
      "title": "Organic Baby Bottles 8oz 4-Pack",
      "category": "baby",
      "condition": "new",
      "quantity": 1,
      "product_description": null,
      "enhanced_description": null,
      "prep_steps": [
        {
          "id": "base-1",
          "title": "Verify ASIN matches listing",
          "instruction": "Confirm the physical item matches the ASIN in your shipment plan.",
          "category": "general",
          "required": true,
          "done": false
        },
        {
          "id": "base-2",
          "title": "Check item condition",
          "instruction": "Verify item condition matches listing (New, Used-Like New, Used-Very Good, etc.).",
          "category": "general",
          "required": true,
          "done": false
        },
        {
          "id": "base-3",
          "title": "Apply FNSKU label",
          "instruction": "Cover original barcode with FNSKU label. Label must be scannable and on a flat surface.",
          "category": "labeling",
          "required": true,
          "done": false
        },
        {
          "id": "baby-1",
          "title": "Poly bag with suffocation warning",
          "instruction": "Place item in a transparent poly bag with a suffocation warning printed on the bag or a label.",
          "category": "packaging",
          "required": true,
          "done": false
        },
        {
          "id": "baby-2",
          "title": "Seal poly bag",
          "instruction": "Seal the poly bag completely (tape, heat seal, or self-sealing).",
          "category": "packaging",
          "required": true,
          "done": false
        }
      ],
      "completed_steps": 0,
      "total_steps": 5,
      "percent_complete": 0.0,
      "is_complete": false
    }
  }
}
```