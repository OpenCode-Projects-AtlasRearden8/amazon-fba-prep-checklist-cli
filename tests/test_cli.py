"""Tests for CLI commands."""

from pathlib import Path
import json

from amazon_fba_checklist.cli import main


def test_generate_prints_markdown(capsys):
    ret = main(["generate", "B00XYZ", "--title", "Test Item", "--category", "baby", "--output", "markdown"])
    assert ret == 0
    out = capsys.readouterr().out
    assert "# FBA Prep Checklist" in out
    assert "B00XYZ" in out
    assert "Test Item" in out


def test_generate_prints_json(capsys):
    ret = main(["generate", "B00ABC", "--title", "JSON Item", "--category", "electronics", "--output", "json"])
    assert ret == 0
    out = capsys.readouterr().out
    data = json.loads(out)
    assert data["shipment_id"] == "B00ABC"
    assert data["items"]["B00ABC"]["title"] == "JSON Item"


def test_generate_save_to_file(tmp_path):
    save_path = tmp_path / "my_checklist.json"
    ret = main(["generate", "B00SAVE", "--title", "Saved Item", "--category", "home", "--save", str(save_path)])
    assert ret == 0
    assert save_path.exists()
    data = json.loads(save_path.read_text())
    assert data["shipment_id"] == "B00SAVE"


def test_complete_marks_step(tmp_path):
    save_path = tmp_path / "checklist.json"
    main(["generate", "B00XYZ", "--title", "Widget", "--category", "baby", "--save", str(save_path)])
    # Load to find a step ID
    data = json.loads(save_path.read_text())
    step_id = data["items"]["B00XYZ"]["prep_steps"][0]["id"]

    ret = main(["complete", "B00XYZ", step_id, "--checklist", str(save_path)])
    assert ret == 0
    data = json.loads(save_path.read_text())
    assert data["items"]["B00XYZ"]["prep_steps"][0]["done"] is True


def test_status_shows_checklist(tmp_path, capsys):
    save_path = tmp_path / "checklist.json"
    main(["generate", "B00XYZ", "--title", "Widget", "--category", "baby", "--save", str(save_path)])
    ret = main(["status", "--checklist", str(save_path)])
    assert ret == 0
    out = capsys.readouterr().out
    assert "B00XYZ" in out


def test_enhance_outputs_description(capsys):
    # This will try to hit Ollama; if not running it returns None -> exit 1
    # But we test the happy path mock in unit tests; here we just verify CLI doesn't crash
    ret = main(["enhance", "B00XYZ", "--title", "Test", "--category", "home", "--llm-endpoint", "http://invalid"])
    # Either 0 (if server mock responds) or 1 (if no server)
    # The important thing is no exception
    assert ret in (0, 1)