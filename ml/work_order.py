"""
ml/work_order.py
----------------
Work Order Generation — produces a structured, human-readable work order
from the complaint context (category, description, assigned technician).

Approach: template-based generation with context injection.
This is intentionally deterministic for hackathon reliability,
but the generate_work_order() signature is designed to be drop-in
replaceable with an LLM call (Gemini / GPT) in production.
"""
import re
import uuid
import logging
from datetime import datetime

logger = logging.getLogger(__name__)

# ── Category-specific action templates ───────────────────────────────────────
ACTION_TEMPLATES: dict[str, list[str]] = {
    "Water": [
        "Inspect the reported water pipeline for visible leaks or damage.",
        "Shut off the local water supply valve before repair if necessary.",
        "Replace or repair the faulty pipe section / joint.",
        "Test water pressure and flow after repair.",
        "Document findings and restore supply — confirm with resident.",
    ],
    "Garbage": [
        "Deploy sanitation team to the reported location immediately.",
        "Clear and collect all accumulated solid waste.",
        "Sanitize the area with disinfectant spray post-collection.",
        "Ensure waste is transported to the nearest processing facility.",
        "Install or replace dustbin if absent — log location for daily route.",
    ],
    "Electricity": [
        "Assess the reported electrical fault / outage at the location.",
        "Isolate the faulty circuit / equipment before any work begins.",
        "Repair or replace damaged wiring, fuses, street light units, or transformer.",
        "Restore power and run 15-minute stability check.",
        "File an incident report with the Electrical Division.",
    ],
    "Road": [
        "Survey the extent of road damage — map pothole / cave-in dimensions.",
        "Place warning cones and barriers around the hazard immediately.",
        "Fill potholes with hot-mix asphalt or cold patch compound.",
        "Compact and level the repaired surface.",
        "Re-paint road markings if affected — inspect surrounding 50 m stretch.",
    ],
    "Sewage": [
        "Locate and inspect the blocked / broken drain / sewer point.",
        "Use hydro-jet or mechanical rod to clear blockage.",
        "Repair or replace damaged drain pipe / manhole cover.",
        "Flush the line with clean water and verify free flow.",
        "Disinfect the area and document the repair in the sewer register.",
    ],
    "Other": [
        "Visit the reported location for an on-site assessment.",
        "Identify the nature and severity of the issue.",
        "Take immediate corrective action within scope of General Services.",
        "Escalate to the appropriate specialized department if required.",
        "Update complaint status and notify the resident upon resolution.",
    ],
}

PRIORITY_MAP: dict[str, str] = {
    "Water": "HIGH",
    "Electricity": "HIGH",
    "Sewage": "HIGH",
    "Road": "MEDIUM",
    "Garbage": "MEDIUM",
    "Other": "LOW",
}


def _extract_keywords(text: str, n: int = 8) -> list[str]:
    """Naive keyword extraction — pull longest meaningful words."""
    words = re.findall(r"\b[a-zA-Z]{4,}\b", text.lower())
    stopwords = {
        "that", "with", "this", "from", "have", "been", "will",
        "near", "area", "main", "very", "also", "about",
    }
    seen: set[str] = set()
    keywords = []
    for w in words:
        if w not in stopwords and w not in seen:
            seen.add(w)
            keywords.append(w)
        if len(keywords) >= n:
            break
    return keywords


# ── Public API ────────────────────────────────────────────────────────────────
def generate_work_order(
    category: str,
    description: str,
    technician: dict[str, str],
    complaint_id: str | None = None,
) -> str:
    """
    Generate a structured work order document.

    Args:
        category:    Complaint category (Water / Garbage / etc.)
        description: Raw complaint description text
        technician:  Dict from technician.assign_technician()
        complaint_id: Optional complaint UUID for reference

    Returns:
        Formatted multi-line work order string.
    """
    now = datetime.now()
    wo_number = f"WO-{now.strftime('%Y%m%d')}-{str(uuid.uuid4())[:6].upper()}"
    priority = PRIORITY_MAP.get(category, "LOW")
    actions = ACTION_TEMPLATES.get(category, ACTION_TEMPLATES["Other"])
    keywords = _extract_keywords(description)
    keyword_str = ", ".join(keywords) if keywords else "general civic issue"

    ref = f"Complaint ID: {complaint_id}" if complaint_id else "Ref: N/A"

    lines = [
        "=" * 60,
        f"  CIVIC SPHERE — WORK ORDER",
        "=" * 60,
        f"  Work Order No : {wo_number}",
        f"  Date Issued   : {now.strftime('%d %B %Y, %I:%M %p')}",
        f"  {ref}",
        "-" * 60,
        f"  Category      : {category}",
        f"  Priority      : {priority}",
        "-" * 60,
        f"  Assigned To   : {technician.get('name', 'TBD')}",
        f"  Role          : {technician.get('type', 'TBD')}",
        f"  Department    : {technician.get('department', 'TBD')}",
        f"  Contact       : {technician.get('contact', 'TBD')}",
        "-" * 60,
        f"  Complaint Summary:",
        f"    {description[:200]}{'...' if len(description) > 200 else ''}",
        f"  Key Issues    : {keyword_str}",
        "-" * 60,
        "  ACTION STEPS:",
    ]
    for i, step in enumerate(actions, 1):
        lines.append(f"    {i}. {step}")

    lines += [
        "-" * 60,
        f"  Expected Resolution: Within 48 hours of issue date.",
        f"  Status after completion: Mark RESOLVED in CivicSphere portal.",
        "=" * 60,
    ]

    return "\n".join(lines)
