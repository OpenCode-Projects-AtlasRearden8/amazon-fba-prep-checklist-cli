# FBA Prep Checklist CLI

A local-first Python CLI that generates formatted FBA prep checklists from ASIN, tracks completion status, and outputs Markdown/JSON for inventory prep. Uses a configurable OpenAI-compatible endpoint (default: Ollama) for product-description enhancement — no API keys required.

Built by [Asdale Dynamics, LLC](https://dylanasdale.github.io).

---

## Features

- **Category-specific prep rules** — Covers 15+ Amazon categories (Baby, Beauty, Electronics, Grocery, Health, Home, Jewelry, Kitchen, Shoes, Toys, Clothing, Sports, Automotive, Industrial, Books)
- **ASIN-driven generation** — Enter an ASIN and optional details; get a full prep checklist with required/optional steps
- **Completion tracking** — Mark steps done; progress saved to JSON file
- **Dual output formats** — Human-readable Markdown or machine-friendly JSON
- **LLM description enhancement** — Optional product description rewriting via any OpenAI-compatible endpoint (Ollama, LM Studio, vLLM, etc.)
- **Zero dependencies** — Pure Python standard library (plus optional `httpx` for LLM calls)
- **Offline-first** — Works without internet when not using LLM enhancement

---

## Installation

```bash
# From source (editable)
git clone https://github.com/asdale-dynamics/fba-prep-checklist-cli
cd fba-prep-checklist-cli
pip install -e .

# Or with test dependencies
pip install -e .[test]
```

## Usage

### Generate a prep checklist (Markdown output)

```bash
fba-prep generate B00XYZ --title "Organic Baby Bottles 8oz 4-Pack" --category baby --output markdown
```

### Generate and save to JSON file

```bash
fba-prep generate B00XYZ --title "Organic Baby Bottles 8oz 4-Pack" --category baby --output json --save checklist.json
```

### Generate with LLM-enhanced product description (requires Ollama running locally)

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

### View checklist status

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

| Category | Aliases | Key Requirements |
|----------|---------|------------------|
| baby | baby_products, baby_and_nursery | Poly bag with suffocation warning, sealed |
| beauty | beauty_and_personal_care | Sealed caps, poly bag if leak risk |
| electronics | consumer_electronics, cell_phones, computers | Anti-static bags, screen protection, battery compliance |
| grocery | grocery_gourmet_food | Expiration >90 days, factory sealed, liquids in poly bags |
| health | health_and_personal_care | Tamper-evident seal, expiration check |
| home | home_and_kitchen, home_improvement | Secure loose parts, protect sharp edges |
| jewelry | jewelry_and_watches | Individual poly bags, padded envelope |
| kitchen | kitchen_and_dining | Bubble wrap glass/ceramic, secure lids |
| shoes | shoes_and_handbags | Shoe box or poly bag, stuff toe box |
| toys | toys_and_games | Age rating label, choking hazard warning, secure loose pieces |
| clothing | apparel, clothing_shoes_jewelry | Poly bag with size label, fold neatly |
| sports | sports_and_outdoors, sporting_goods | Inflate/deflate, protect sharp parts |
| automotive | automotive_parts | Drain fluids, cap open ports |
| industrial | industrial_scientific | Secure moving parts, team lift labels >50 lbs |
| books | — | Remove damaged dust jacket, wrap collectibles |

Use `--category` with any of the aliases above.

---

## Configuration

Environment variables (optional):

```bash
export FBA_PREP_LLM_ENDPOINT="http://localhost:11434/v1"
export FBA_PREP_LLM_MODEL="llama3.2"
```

Or pass via CLI flags: `--llm-endpoint`, `--llm-model`.

---

## Development

### Run tests

```bash
pip install -e .[test]
pytest -v
```

### Project structure

```
amazon_fba_checklist/
├── cli.py          # CLI entry point
├── checklist.py    # Checklist generation, formatting, completion
├── llm.py          # Ollama/OpenAI-compatible client
├── models.py       # Data classes (FbaItem, Checklist, PrepStep)
├── rules.py        # Category-specific prep rules
└── storage.py      # JSON file persistence
```

---

## License

MIT License — Copyright (c) 2026 Asdale Dynamics, LLC