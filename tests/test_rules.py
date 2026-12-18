"""Tests for FBA prep rules."""

from amazon_fba_checklist.rules import get_prep_steps, normalize_category, get_available_categories
from amazon_fba_checklist.models import PrepStep


def test_get_prep_steps_returns_base_plus_category():
    steps = get_prep_steps("electronics")
    # Base steps are always included
    labels = [s.id for s in steps]
    assert "base-1" in labels
    assert "base-3" in labels
    # Electronics specific steps
    assert "electronics-4" in labels  # battery compliance
    assert any(s.category == "safety" for s in steps)


def test_get_prep_steps_all_have_required_flag():
    for step in get_prep_steps("baby"):
        assert isinstance(step.required, bool)
        assert isinstance(step.done, bool)
        assert isinstance(step.instruction, str) and step.instruction


def test_normalize_category_aliases():
    assert normalize_category("Baby Products") == "baby"
    assert normalize_category("Home & Kitchen") == "home"
    assert normalize_category("clothing_shoes_jewelry") == "clothing"
    assert normalize_category("Grocery & Gourmet Food") == "grocery"


def test_get_available_categories_returns_list():
    cats = get_available_categories()
    assert isinstance(cats, list)
    assert len(cats) > 0
    assert "baby" in cats
    assert "electronics" in cats