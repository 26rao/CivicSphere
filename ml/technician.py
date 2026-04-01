"""
ml/technician.py
----------------
Technician Assignment — maps complaint category to the appropriate
technician type and name.

This is a deterministic rule-based module (no ML needed here).
In production this would query the municipal workforce database.
"""
import logging

logger = logging.getLogger(__name__)

# ── Assignment Map ────────────────────────────────────────────────────────────
# category → {"type": technician role, "name": assigned person, "contact": phone}
ASSIGNMENT_MAP: dict[str, dict[str, str]] = {
    "Water": {
        "type": "Plumber",
        "name": "Rajesh Kumar",
        "contact": "+91-98765-11001",
        "department": "Water Supply Board",
    },
    "Garbage": {
        "type": "Sanitation Worker",
        "name": "Priya Nair",
        "contact": "+91-98765-22002",
        "department": "Solid Waste Management",
    },
    "Electricity": {
        "type": "Electrician",
        "name": "Suresh Mehta",
        "contact": "+91-98765-33003",
        "department": "BESCOM / Electrical Division",
    },
    "Road": {
        "type": "Civil Engineer",
        "name": "Amit Sharma",
        "contact": "+91-98765-44004",
        "department": "Public Works Department",
    },
    "Sewage": {
        "type": "Plumber / Drain Technician",
        "name": "Ramesh Joshi",
        "contact": "+91-98765-55005",
        "department": "Sewage & Drainage Board",
    },
    "Other": {
        "type": "General Maintenance",
        "name": "Kiran Patel",
        "contact": "+91-98765-66006",
        "department": "Municipal General Services",
    },
}


# ── Public API ────────────────────────────────────────────────────────────────
def assign_technician(category: str) -> dict[str, str]:
    """
    Return the technician assignment for a given complaint category.

    Args:
        category: One of Water | Garbage | Electricity | Road | Sewage | Other

    Returns:
        dict with keys: type, name, contact, department
    """
    result = ASSIGNMENT_MAP.get(category)
    if result is None:
        logger.warning("Unknown category '%s'; falling back to 'Other'.", category)
        result = ASSIGNMENT_MAP["Other"]
    return dict(result)  # return a copy


def list_all_technicians() -> list[dict]:
    """Return all technician assignments (useful for admin/dashboard)."""
    return [
        {"category": cat, **info}
        for cat, info in ASSIGNMENT_MAP.items()
    ]
