"""FBA prep rules by product category.

Rules derived from Amazon FBA Prep Requirements documentation.
Each category maps to a set of required/optional prep steps.
"""

from __future__ import annotations

import copy
from typing import Optional

from amazon_fba_checklist.models import PrepStep


# Base prep steps that apply to all items
BASE_STEPS = [
    PrepStep(
        id="base-1",
        title="Verify ASIN matches listing",
        instruction="Confirm the physical item matches the ASIN in your shipment plan.",
        category="general",
        required=True,
    ),
    PrepStep(
        id="base-2",
        title="Check item condition",
        instruction="Verify item condition matches listing (New, Used-Like New, Used-Very Good, etc.).",
        category="general",
        required=True,
    ),
    PrepStep(
        id="base-3",
        title="Apply FNSKU label",
        instruction="Cover original barcode with FNSKU label. Label must be scannable and on a flat surface.",
        category="labeling",
        required=True,
    ),
]

# Category-specific prep steps
CATEGORY_RULES: dict[str, list[PrepStep]] = {
    "baby": [
        PrepStep(
            id="baby-1",
            title="Poly bag with suffocation warning",
            instruction="Place item in a transparent poly bag with a suffocation warning printed on the bag or a label.",
            category="packaging",
            required=True,
        ),
        PrepStep(
            id="baby-2",
            title="Seal poly bag",
            instruction="Seal the poly bag completely (tape, heat seal, or self-sealing).",
            category="packaging",
            required=True,
        ),
    ],
    "beauty": [
        PrepStep(
            id="beauty-1",
            title="Seal liquids and creams",
            instruction="All liquids, gels, creams, and aerosols must have sealed caps. Apply additional tape if needed.",
            category="packaging",
            required=True,
        ),
        PrepStep(
            id="beauty-2",
            title="Poly bag if leak risk",
            instruction="If product could leak during transit, place in a poly bag and seal.",
            category="packaging",
            required=False,
        ),
    ],
    "books": [
        PrepStep(
            id="books-1",
            title="Remove dust jacket if damaged",
            instruction="Remove dust jacket if torn or damaged. Otherwise leave intact.",
            category="packaging",
            required=False,
        ),
        PrepStep(
            id="books-2",
            title="Wrap if collectible/expensive",
            instruction="For collectible or expensive books (>$25), wrap in bubble wrap or poly bag.",
            category="packaging",
            required=False,
        ),
    ],
    "electronics": [
        PrepStep(
            id="electronics-1",
            title="Include all accessories",
            instruction="Ensure all cables, chargers, manuals, and accessories are included.",
            category="packaging",
            required=True,
        ),
        PrepStep(
            id="electronics-2",
            title="Anti-static bag for components",
            instruction="Place bare circuit boards, hard drives, or memory in anti-static bags.",
            category="packaging",
            required=True,
        ),
        PrepStep(
            id="electronics-3",
            title="Protect screens",
            instruction="Apply screen protector or place screen-side down in packaging.",
            category="packaging",
            required=True,
        ),
        PrepStep(
            id="electronics-4",
            title="Battery compliance",
            instruction="For lithium batteries: ensure installed in device, or follow IATA regulations for loose batteries.",
            category="safety",
            required=True,
        ),
    ],
    "grocery": [
        PrepStep(
            id="grocery-1",
            title="Check expiration date",
            instruction="Ensure expiration date is > 90 days from receipt at fulfillment center.",
            category="safety",
            required=True,
        ),
        PrepStep(
            id="grocery-2",
            title="Seal all containers",
            instruction="All containers must be factory sealed. No opened or repackaged items.",
            category="packaging",
            required=True,
        ),
        PrepStep(
            id="grocery-3",
            title="Poly bag for liquids",
            instruction="Liquids must be in poly bags with suffocation warning if > 4 oz.",
            category="packaging",
            required=True,
        ),
    ],
    "health": [
        PrepStep(
            id="health-1",
            title="Seal and tamper-evident",
            instruction="All supplements, medications, and health products must be factory sealed with tamper-evident seal.",
            category="safety",
            required=True,
        ),
        PrepStep(
            id="health-2",
            title="Expiration date check",
            instruction="Verify expiration date > 90 days from fulfillment center receipt.",
            category="safety",
            required=True,
        ),
    ],
    "home": [
        PrepStep(
            id="home-1",
            title="Secure loose parts",
            instruction="Tape or bag loose parts (screws, hardware) to main item or include in poly bag.",
            category="packaging",
            required=True,
        ),
        PrepStep(
            id="home-2",
            title="Protect sharp edges",
            instruction="Cover sharp edges with cardboard or bubble wrap to prevent puncturing boxes.",
            category="safety",
            required=True,
        ),
    ],
    "jewelry": [
        PrepStep(
            id="jewelry-1",
            title="Individual poly bags",
            instruction="Each jewelry item in its own poly bag to prevent tangling/scratching.",
            category="packaging",
            required=True,
        ),
        PrepStep(
            id="jewelry-2",
            title="Padded envelope or box",
            instruction="Ship in padded envelope or small box, not loose in poly bag.",
            category="packaging",
            required=True,
        ),
    ],
    "kitchen": [
        PrepStep(
            id="kitchen-1",
            title="Wrap glass/ceramic",
            instruction="Wrap all glass, ceramic, and breakable items in bubble wrap (min 3/16\" bubbles).",
            category="packaging",
            required=True,
        ),
        PrepStep(
            id="kitchen-2",
            title="Secure lids",
            instruction="Tape lids on containers to prevent opening during transit.",
            category="packaging",
            required=True,
        ),
    ],
    "shoes": [
        PrepStep(
            id="shoes-1",
            title="Shoe box or poly bag",
            instruction="Ship in original shoe box, or place each pair in a poly bag.",
            category="packaging",
            required=True,
        ),
        PrepStep(
            id="shoes-2",
            title="Stuff toe box",
            instruction="Stuff toe box with paper to maintain shape.",
            category="packaging",
            required=False,
        ),
    ],
    "toys": [
        PrepStep(
            id="toys-1",
            title="Age rating label visible",
            instruction="Ensure age rating (e.g., '3+', '8+') is visible on packaging.",
            category="labeling",
            required=True,
        ),
        PrepStep(
            id="toys-2",
            title="Small parts warning",
            instruction="If contains small parts, 'Choking hazard - not for children under 3' must be on packaging.",
            category="labeling",
            required=True,
        ),
        PrepStep(
            id="toys-3",
            title="Secure loose pieces",
            instruction="Bag or tape loose pieces (LEGO, puzzle pieces) to main item.",
            category="packaging",
            required=True,
        ),
    ],
    "clothing": [
        PrepStep(
            id="clothing-1",
            title="Poly bag with size label",
            instruction="Each item in poly bag with size clearly marked on outside.",
            category="packaging",
            required=True,
        ),
        PrepStep(
            id="clothing-2",
            title="Fold neatly",
            instruction="Fold items neatly to prevent creasing. Do not vacuum seal.",
            category="packaging",
            required=True,
        ),
    ],
    "sports": [
        PrepStep(
            id="sports-1",
            title="Inflate/deflate as needed",
            instruction="Inflate balls to proper pressure. Deflate large inflatables for shipping.",
            category="packaging",
            required=True,
        ),
        PrepStep(
            id="sports-2",
            title="Protect sharp/pointed parts",
            instruction="Cover cleats, spikes, or sharp edges with tape or padding.",
            category="safety",
            required=True,
        ),
    ],
    "automotive": [
        PrepStep(
            id="auto-1",
            title="Drain fluids",
            instruction="Drain all fluids (oil, coolant, fuel) from parts before shipping.",
            category="safety",
            required=True,
        ),
        PrepStep(
            id="auto-2",
            title="Cap open ports",
            instruction="Cap all open ports on engines, transmissions, pumps to prevent contamination.",
            category="packaging",
            required=True,
        ),
    ],
    "industrial": [
        PrepStep(
            id="industrial-1",
            title="Secure moving parts",
            instruction="Immobilize moving parts with zip ties, tape, or strapping.",
            category="safety",
            required=True,
        ),
        PrepStep(
            id="industrial-2",
            title="Label heavy items",
            instruction="Items > 50 lbs require 'Team Lift' label on box.",
            category="labeling",
            required=True,
        ),
    ],
}

# Category aliases for common Amazon categories
CATEGORY_ALIASES = {
    "baby_products": "baby",
    "baby_and_nursery": "baby",
    "beauty_and_personal_care": "beauty",
    "health_and_personal_care": "health",
    "health_personal_care": "health",
    "home_and_kitchen": "home",
    "home_improvement": "home",
    "kitchen_and_dining": "kitchen",
    "electronics_accessories": "electronics",
    "consumer_electronics": "electronics",
    "cell_phones": "electronics",
    "computers": "electronics",
    "sports_and_outdoors": "sports",
    "sporting_goods": "sports",
    "toys_and_games": "toys",
    "clothing_shoes_jewelry": "clothing",
    "apparel": "clothing",
    "shoes_and_handbags": "shoes",
    "jewelry_and_watches": "jewelry",
    "automotive_parts": "automotive",
    "industrial_scientific": "industrial",
    "grocery_gourmet_food": "grocery",
    "grocery": "grocery",
    "grocery_and_gourmet_food": "grocery",
    "pet_supplies": "home",  # General home rules apply
    "office_products": "home",
    "tools_home_improvement": "home",
    "arts_crafts_sewing": "home",
    "musical_instruments": "electronics",  # Similar handling
    "video_games": "electronics",
    "software": "electronics",
}


def normalize_category(category: str) -> str:
    """Normalize a category string to a known rule key."""
    cat = category.lower().strip().replace(" ", "_").replace("&", "and").replace("-", "_")
    return CATEGORY_ALIASES.get(cat, cat)


def get_prep_steps(category: str) -> list[PrepStep]:
    """Get all prep steps for a category (base + category-specific)."""
    norm_cat = normalize_category(category)
    steps = copy.deepcopy(BASE_STEPS)
    if norm_cat in CATEGORY_RULES:
        steps.extend(copy.deepcopy(CATEGORY_RULES[norm_cat]))
    return steps


def get_available_categories() -> list[str]:
    """Get list of all known categories with custom rules."""
    return sorted(CATEGORY_RULES.keys())