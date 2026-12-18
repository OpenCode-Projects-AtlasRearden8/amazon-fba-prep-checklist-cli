"""CLI entry point for the FBA prep checklist tool."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path
from typing import Optional

from amazon_fba_checklist.checklist import (
    enhance_description_for_item,
    format_json,
    format_markdown,
    add_item_to_checklist,
    create_checklist,
    mark_step_done,
)
from amazon_fba_checklist.llm import OllamaClient
from amazon_fba_checklist.storage import ChecklistStorage


def main(argv: Optional[list[str]] = None) -> int:
    parser = argparse.ArgumentParser(
        prog="fba-prep",
        description="Generate formatted FBA prep checklists from ASIN, track completion, output Markdown/JSON",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    # --- generate subcommand ---
    gen = sub.add_parser("generate", help="Generate a prep checklist from an ASIN")
    gen.add_argument("asin", help="Amazon ASIN for the product")
    gen.add_argument("--title", default="", help="Product title (optional, LLM can enhance it)")
    gen.add_argument("--category", default="", help="Product category (default: home)")
    gen.add_argument("--condition", default="new", choices=["new", "used", "collectible"], help="Item condition")
    gen.add_argument("--quantity", type=int, default=1, help="Quantity being shipped")
    gen.add_argument("--output", choices=["markdown", "json"], default="markdown", help="Output format")
    gen.add_argument("--save", metavar="PATH", default="", help="Save checklist to JSON file path")
    gen.add_argument("--enhance", action="store_true", help="Enhance product description via LLM")
    gen.add_argument("--no-llm", action="store_true", help="Skip LLM enhancement even if --enhance given")
    gen.add_argument("--llm-endpoint", default="http://localhost:11434/v1", help="OpenAI-compatible endpoint URL")
    gen.add_argument("--llm-model", default="llama3.2", help="Model name for the LLM endpoint")

    # --- complete subcommand ---
    comp = sub.add_parser("complete", help="Mark a prep step as done")
    comp.add_argument("asin", help="ASIN of the item")
    comp.add_argument("step_id", help="Prep step ID to mark as done")
    comp.add_argument("--checklist", default="checklist.json", help="Path to checklist JSON file")

    # --- status subcommand ---
    stat = sub.add_parser("status", help="Show checklist completion status")
    stat.add_argument("--checklist", default="checklist.json", help="Path to checklist JSON file")

    # --- enhance subcommand ---
    enh = sub.add_parser("enhance", help="Enhance product description via LLM")
    enh.add_argument("asin", help="Amazon ASIN")
    enh.add_argument("--title", default="", help="Product title")
    enh.add_argument("--category", default="", help="Product category")
    enh.add_argument("--current-desc", default="", help="Current description text")
    enh.add_argument("--llm-endpoint", default="http://localhost:11434/v1", help="OpenAI-compatible endpoint URL")
    enh.add_argument("--llm-model", default="llama3.2", help="Model name for the LLM endpoint")
    enh.add_argument("--output", choices=["stdout", "file"], default="stdout", help="Output destination")
    enh.add_argument("--file", metavar="PATH", default="", help="File to write enhanced description (with --output file)")

    args = parser.parse_args(argv)

    if args.command == "generate":
        return cmd_generate(args)
    elif args.command == "complete":
        return cmd_complete(args)
    elif args.command == "status":
        return cmd_status(args)
    elif args.command == "enhance":
        return cmd_enhance(args)

    return 1


def cmd_generate(args) -> int:
    """Handle the generate subcommand."""
    shipment_id = args.asin.upper()
    storage = None
    if args.save:
        storage = ChecklistStorage(Path(args.save))

    category = args.category or "home"

    checklist = create_checklist(shipment_id=shipment_id)
    item = add_item_to_checklist(
        checklist,
        asin=shipment_id,
        title=args.title or f"ASIN {args.asin.upper()}",
        category=category,
        condition=args.condition,
        quantity=args.quantity,
    )

    if args.enhance and not args.no_llm:
        client = OllamaClient(base_url=args.llm_endpoint, model=args.llm_model)
        enhanced = enhance_description_for_item(item, client)
        if enhanced:
            item.enhanced_description = enhanced
        client.close()

    if storage:
        storage.save(checklist)

    output_format = args.output
    if output_format == "markdown":
        print(format_markdown(checklist))
    elif output_format == "json":
        print(format_json(checklist))

    return 0


def cmd_complete(args) -> int:
    """Handle the complete subcommand."""
    shipment_id = args.asin.upper()
    storage = ChecklistStorage(Path(args.checklist))
    if not storage.exists(shipment_id):
        print(f"Error: Checklist file '{args.checklist}' not found.", file=sys.stderr)
        return 1

    checklist = storage.load(shipment_id)
    if not checklist:
        print("Error: Could not load checklist.", file=sys.stderr)
        return 1

    success = mark_step_done(checklist, shipment_id, args.step_id)
    if not success:
        print(f"Error: ASIN '{shipment_id}' or step ID '{args.step_id}' not found.", file=sys.stderr)
        return 1

    storage.save(checklist)
    print(f"Marked step '{args.step_id}' as done for ASIN '{shipment_id}'.")
    return 0


def cmd_status(args) -> int:
    """Handle the status subcommand."""
    storage = ChecklistStorage(Path(args.checklist))
    if not storage.list_checklists():
        print(f"Error: Checklist file '{args.checklist}' not found.", file=sys.stderr)
        return 1

    shipment_id = storage.list_checklists()[0]
    checklist = storage.load(shipment_id)
    if not checklist:
        print("Error: Could not load checklist.", file=sys.stderr)
        return 1

    md = format_markdown(checklist)
    print(md)
    return 0


def cmd_enhance(args) -> int:
    """Handle the enhance subcommand."""
    client = OllamaClient(base_url=args.llm_endpoint, model=args.llm_model)
    enhanced = client.enhance_product_description(
        asin=args.asin.upper(),
        title=args.title or "",
        current_description=args.current_desc or None,
        category=args.category or "home",
    )
    client.close()

    if not enhanced:
        print("Warning: LLM enhancement returned no result.", file=sys.stderr)
        return 1

    if args.output == "stdout":
        print(enhanced)
    elif args.output == "file":
        if not args.file:
            print("--file path required with --output file", file=sys.stderr)
            return 1
        Path(args.file).write_text(enhanced, encoding="utf-8")
        print(f"Enhanced description written to {args.file}")

    return 0