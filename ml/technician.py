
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
  
    result = ASSIGNMENT_MAP.get(category)
    if result is None:
        logger.warning("Unknown category '%s'; falling back to 'Other'.", category)
        result = ASSIGNMENT_MAP["Other"]
    return dict(result)  # return a copy


def list_all_technicians() -> list[dict]:
    
    return [
        {"category": cat, **info}
        for cat, info in ASSIGNMENT_MAP.items()
    ]
