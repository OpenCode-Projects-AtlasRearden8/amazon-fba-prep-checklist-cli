"""Tests for checklist generation and formatting."""

from amazon_fba_checklist.checklist import (
    create_checklist,
    add_item_to_checklist,
    mark_step_done,
    format_markdown,
    format_json,
)
from amazon_fba_checklist.rules import get_prep_steps


def test_create_checklist():
    c = create_checklist("SHIP-1")
    assert c.shipment_id == "SHIP-1"
    assert c.item_count == 0


def test_add_item_generates_prep_steps():
    c = create_checklist("SHIP-1")
    item = add_item_to_checklist(c, "B00XYZ", "Widget", "baby", condition="new", quantity=2)
    assert item.asin == "B00XYZ"
    assert item.title == "Widget"
    assert item.category == "baby"
    assert item.quantity == 2
    assert item.total_steps > 0
    assert item.completed_steps == 0
    assert item.percent_complete == 0.0


def test_mark_step_done():
    c = create_checklist("SHIP-1")
    add_item_to_checklist(c, "B00XYZ", "Widget", "baby")
    item = c.get_item("B00XYZ")
    step_ids = [s.id for s in item.prep_steps]

    # Mark first step done
    assert mark_step_done(c, "B00XYZ", step_ids[0]) is True
    item = c.get_item("B00XYZ")
    step = next(s for s in item.prep_steps if s.id == step_ids[0])
    assert step.done is True
    assert item.completed_steps == 1
    assert item.percent_complete > 0

    # Mark all steps done
    for sid in step_ids:
        mark_step_done(c, "B00XYZ", sid)
    item = c.get_item("B00XYZ")
    assert item.is_complete is True
    assert item.percent_complete == 100.0


def test_mark_nonexistent_step_returns_false():
    c = create_checklist("SHIP-1")
    add_item_to_checklist(c, "B00XYZ", "Widget", "home")
    assert mark_step_done(c, "B00XYZ", "fake-id") is False
    assert mark_step_done(c, "FAKE", "base-1") is False


def test_format_markdown_contains_key_fields():
    c = create_checklist("SHIP-1")
    add_item_to_checklist(c, "B00XYZ", "Baby Bottle", "baby", condition="new", quantity=1)
    md = format_markdown(c)
    assert "# FBA Prep Checklist" in md
    assert "SHIP-1" in md
    assert "B00XYZ" in md
    assert "Baby Bottle" in md
    assert "[ ]" in md  # incomplete checklist


def test_format_json_structure():
    import json
    c = create_checklist("SHIP-1")
    add_item_to_checklist(c, "B00XYZ", "Widget", "electronics")
    data = json.loads(format_json(c))
    assert data["shipment_id"] == "SHIP-1"
    assert "B00XYZ" in data["items"]
    assert data["items"]["B00XYZ"]["title"] == "Widget"
    assert isinstance(data["items"]["B00XYZ"]["prep_steps"], list)
    assert len(data["items"]["B00XYZ"]["prep_steps"]) > 0