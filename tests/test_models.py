"""Tests for the FBA prep checklist core models."""

from amazon_fba_checklist.models import PrepStep, FbaItem, Checklist


def test_prep_step_creation():
    step = PrepStep(
        id="step-1",
        title="Apply label",
        instruction="Apply FNSKU label.",
        category="labeling",
        required=True,
        done=False,
    )
    assert step.id == "step-1"
    assert step.title == "Apply label"
    assert step.category == "labeling"
    assert step.required is True
    assert step.done is False


def test_fba_item_incomplete_by_default():
    step = PrepStep(id="s", title="Do", instruction="Do it", category="general")
    item = FbaItem(
        asin="B00XYZ",
        title="Widget",
        category="home",
        prep_steps=[step],
        completed_steps=0,
        total_steps=1,
    )
    assert item.is_complete is False
    assert item.percent_complete == 0.0


def test_fba_item_complete_when_all_done():
    step = PrepStep(id="s", title="Do", instruction="Do it", category="general", done=True)
    item = FbaItem(
        asin="B00XYZ",
        title="Widget",
        category="home",
        prep_steps=[step],
        completed_steps=1,
        total_steps=1,
    )
    assert item.is_complete is True
    assert item.percent_complete == 100.0


def test_checklist_add_and_get_item():
    checklist = Checklist(shipment_id="SHIP-001")
    item = FbaItem(asin="B00XYZ", title="Widget", category="home")
    checklist.add_item(item)
    assert checklist.get_item("B00XYZ") is item
    assert checklist.get_item("NOPE") is None
    assert checklist.item_count == 1


def test_checklist_percent_complete():
    checklist = Checklist(shipment_id="SHIP-001")
    i1 = FbaItem(asin="A1", title="Item 1", category="home", completed_steps=1, total_steps=2)
    i2 = FbaItem(asin="A2", title="Item 2", category="electronics", completed_steps=2, total_steps=2)
    checklist.add_item(i1)
    checklist.add_item(i2)
    assert checklist.percent_complete == 75.0  # 3 of 4 done


def test_checklist_no_items_zero_percent():
    checklist = Checklist(shipment_id="EMPTY")
    assert checklist.percent_complete == 0.0