"""Tests for ChecklistStorage."""

from pathlib import Path
from amazon_fba_checklist.storage import ChecklistStorage
from amazon_fba_checklist.models import Checklist, FbaItem, PrepStep


def test_save_and_load_cycle():
    storage = ChecklistStorage(Path("/tmp/test_storage"))
    checklist = Checklist(shipment_id="TEST-001")
    item = FbaItem(
        asin="B00XYZ",
        title="Widget",
        category="home",
        prep_steps=[PrepStep(id="s", title="Do", instruction="Do it", category="general")],
        completed_steps=0,
        total_steps=1,
    )
    checklist.add_item(item)

    # Save
    storage.save(checklist)

    # Load
    loaded = storage.load("TEST-001")
    assert loaded is not None
    assert loaded.shipment_id == "TEST-001"
    assert loaded.item_count == 1
    assert loaded.get_item("B00XYZ").title == "Widget"

    # Exists
    assert storage.exists("TEST-001") is True
    assert storage.exists("MISSING") is False

    # List
    listed = storage.list_checklists()
    assert "TEST-001" in listed


def test_load_nonexistent_returns_none():
    storage = ChecklistStorage(Path("/tmp/nonexistent_dir_xyz"))
    assert storage.load("nope") is None