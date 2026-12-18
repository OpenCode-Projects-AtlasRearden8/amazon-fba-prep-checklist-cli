"""Checklist generation, completion tracking, and output formatting."""

from __future__ import annotations

from datetime import datetime, timezone
from typing import Optional

from amazon_fba_checklist.models import Checklist, FbaItem, PrepStep
from amazon_fba_checklist.rules import get_prep_steps
from amazon_fba_checklist.storage import ChecklistStorage
from amazon_fba_checklist.llm import OllamaClient


def create_checklist(shipment_id: str) -> Checklist:
    """Create a new empty checklist."""
    return Checklist(shipment_id=shipment_id)


def add_item_to_checklist(
    checklist: Checklist,
    asin: str,
    title: str,
    category: str,
    condition: str = "new",
    quantity: int = 1,
    product_description: Optional[str] = None,
) -> FbaItem:
    """Add an item to a checklist, generating prep steps from category rules."""
    steps = get_prep_steps(category)
    total = len(steps)
    item = FbaItem(
        asin=asin,
        title=title,
        category=category,
        condition=condition,
        quantity=quantity,
        product_description=product_description,
        prep_steps=steps,
        completed_steps=0,
        total_steps=total,
        percent_complete=0.0,
    )
    checklist.add_item(item)
    return item


def mark_step_done(checklist: Checklist, asin: str, step_id: str) -> bool:
    """Mark a prep step as done. Returns True if step was found and updated."""
    item = checklist.get_item(asin)
    if not item:
        return False
    for step in item.prep_steps:
        if step.id == step_id:
            step.done = True
            item.completed_steps = sum(1 for s in item.prep_steps if s.done)
            item.percent_complete = (
                round(100.0 * item.completed_steps / item.total_steps, 1)
                if item.total_steps > 0 else 0.0
            )
            checklist.updated_at = datetime.now(timezone.utc).isoformat()
            return True
    return False


def format_markdown(checklist: Checklist) -> str:
    """Render a checklist as Markdown."""
    lines = [f"# FBA Prep Checklist — Shipment: {checklist.shipment_id}"]
    lines.append(f"Created: {checklist.created_at}")
    lines.append(f"Updated: {checklist.updated_at}")
    lines.append(f"Items: {checklist.item_count} | Completion: {checklist.percent_complete}%")
    lines.append("")

    for asin, item in checklist.items.items():
        lines.append(f"## ASIN: {asin} — {item.title}")
        lines.append(f"- **Category:** {item.category}")
        lines.append(f"- **Condition:** {item.condition}")
        lines.append(f"- **Quantity:** {item.quantity}")
        lines.append(f"- **Progress:** {item.completed_steps}/{item.total_steps} ({item.percent_complete}%)")
        if item.product_description:
            lines.append(f"- **Description:** {item.product_description}")
        if item.enhanced_description:
            lines.append(f"- **Enhanced Description:** {item.enhanced_description}")
        lines.append("")
        lines.append("### Prep Steps")
        lines.append("")
        lines.append("| # | Step | Required | Done |")
        lines.append("|---|------|----------|------|")
        for i, step in enumerate(item.prep_steps, 1):
            marker = "[x]" if step.done else "[ ]"
            required = "Yes" if step.required else "No"
            lines.append(f"| {i} | {step.title} — {step.instruction} | {required} | {marker} |")
        lines.append("")
        lines.append("")

    return "\n".join(lines)


def format_json(checklist: Checklist) -> str:
    """Render a checklist as JSON."""
    import json
    from datetime import datetime, timezone

    checklist.updated_at = datetime.now(timezone.utc).isoformat()

    items = {}
    for asin, item in checklist.items.items():
        items[asin] = {
            "asin": item.asin,
            "title": item.title,
            "category": item.category,
            "condition": item.condition,
            "quantity": item.quantity,
            "product_description": item.product_description,
            "enhanced_description": item.enhanced_description,
            "prep_steps": [
                {
                    "id": step.id,
                    "title": step.title,
                    "instruction": step.instruction,
                    "category": step.category,
                    "required": step.required,
                    "done": step.done,
                }
                for step in item.prep_steps
            ],
            "completed_steps": item.completed_steps,
            "total_steps": item.total_steps,
            "percent_complete": item.percent_complete,
            "is_complete": item.is_complete,
        }

    data = {
        "shipment_id": checklist.shipment_id,
        "created_at": checklist.created_at,
        "updated_at": checklist.updated_at,
        "item_count": checklist.item_count,
        "completion_percent": checklist.percent_complete,
        "items": items,
    }
    return json.dumps(data, indent=2)


def enhance_description_for_item(
    item: FbaItem,
    client: Optional[OllamaClient] = None,
) -> Optional[str]:
    """Use the LLM to enhance a product description for an item.

    Returns the enhanced description string, or None if enhancement fails
    or no client is provided.
    """
    if client is None:
        return None
    return client.enhance_product_description(
        asin=item.asin,
        title=item.title,
        current_description=item.product_description,
        category=item.category,
    )