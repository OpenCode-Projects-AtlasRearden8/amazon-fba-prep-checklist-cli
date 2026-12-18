"""JSON file storage for checklist completion tracking."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Optional

from amazon_fba_checklist.models import Checklist, FbaItem, PrepStep


class ChecklistStorage:
    """Persist checklists to JSON files.

    The storage_path can be either a file path (single checklist) or a directory
    (multiple checklists stored as <shipment_id>.json inside the directory).
    """

    def __init__(self, storage_path: Path) -> None:
        self.storage_path = Path(storage_path)
        # File mode: path ends with .json (even if file doesn't exist yet)
        if self.storage_path.suffix == ".json":
            self._is_file_mode = True
        else:
            self.storage_path.mkdir(parents=True, exist_ok=True)
            self._is_file_mode = False

    def _get_path(self, shipment_id: str) -> Path:
        if self._is_file_mode:
            return self.storage_path
        return self.storage_path / f"{shipment_id}.json"

    def save(self, checklist: Checklist) -> None:
        """Save checklist to JSON file."""
        path = self._get_path(checklist.shipment_id)
        data = self._serialize(checklist)
        path.write_text(json.dumps(data, indent=2), encoding="utf-8")

    def load(self, shipment_id: str) -> Optional[Checklist]:
        """Load checklist from JSON file. Returns None if not found."""
        path = self._get_path(shipment_id)
        if not path.exists():
            return None
        data = json.loads(path.read_text(encoding="utf-8"))
        return self._deserialize(data)

    def exists(self, shipment_id: str) -> bool:
        return self._get_path(shipment_id).exists()

    def list_checklists(self) -> list[str]:
        """List all saved shipment IDs."""
        if self._is_file_mode:
            # In file mode, there's only one checklist; return the shipment_id from the file name
            return [self.storage_path.stem]
        return [p.stem.replace(".json", "") for p in self.storage_path.glob("*.json")]

    def _serialize(self, checklist: Checklist) -> dict:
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
            }
        return {
            "shipment_id": checklist.shipment_id,
            "created_at": checklist.created_at,
            "updated_at": checklist.updated_at,
            "items": items,
        }

    def _deserialize(self, data: dict) -> Checklist:
        checklist = Checklist(
            shipment_id=data["shipment_id"],
            created_at=data.get("created_at", ""),
            updated_at=data.get("updated_at", ""),
        )
        for asin, item_data in data.get("items", {}).items():
            steps = [
                PrepStep(
                    id=s["id"],
                    title=s["title"],
                    instruction=s["instruction"],
                    category=s["category"],
                    required=s["required"],
                    done=s["done"],
                )
                for s in item_data.get("prep_steps", [])
            ]
            item = FbaItem(
                asin=item_data["asin"],
                title=item_data["title"],
                category=item_data["category"],
                condition=item_data.get("condition", "new"),
                quantity=item_data.get("quantity", 1),
                product_description=item_data.get("product_description"),
                enhanced_description=item_data.get("enhanced_description"),
                prep_steps=steps,
                completed_steps=item_data.get("completed_steps", 0),
                total_steps=item_data.get("total_steps", 0),
                percent_complete=item_data.get("percent_complete", 0.0),
            )
            checklist.add_item(item)
        return checklist