"""Data models for the FBA prep checklist tool."""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Optional


@dataclass
class PrepStep:
    """A single preparation step for an FBA shipment item."""

    id: str
    title: str
    instruction: str
    category: str
    required: bool = True
    done: bool = False


@dataclass
class FbaItem:
    """An item being prepped for an FBA shipment."""

    asin: str
    title: str
    category: str
    condition: str = "new"
    quantity: int = 1
    product_description: Optional[str] = None
    enhanced_description: Optional[str] = None
    prep_steps: list[PrepStep] = field(default_factory=list)
    completed_steps: int = 0
    total_steps: int = 0
    percent_complete: float = 0.0

    def __post_init__(self) -> None:
        if self.total_steps > 0:
            self.percent_complete = round(100.0 * self.completed_steps / self.total_steps, 1)
        else:
            self.percent_complete = 0.0

    @property
    def is_complete(self) -> bool:
        return self.total_steps > 0 and all(step.done for step in self.prep_steps)


@dataclass
class Checklist:
    """A collection of FBA items being prepped for shipment."""

    shipment_id: str
    created_at: str = field(default_factory=lambda: datetime.now(timezone.utc).isoformat())
    updated_at: str = field(default_factory=lambda: datetime.now(timezone.utc).isoformat())
    items: dict[str, FbaItem] = field(default_factory=dict)

    def add_item(self, item: FbaItem) -> None:
        self.items[item.asin] = item
        self.updated_at = datetime.now(timezone.utc).isoformat()

    def get_item(self, asin: str) -> Optional[FbaItem]:
        return self.items.get(asin)

    @property
    def item_count(self) -> int:
        return len(self.items)

    @property
    def total_steps(self) -> int:
        return sum(item.total_steps for item in self.items.values())

    @property
    def completed_steps(self) -> int:
        return sum(item.completed_steps for item in self.items.values())

    @property
    def percent_complete(self) -> float:
        if self.total_steps == 0:
            return 0.0
        return round(100.0 * self.completed_steps / self.total_steps, 1)