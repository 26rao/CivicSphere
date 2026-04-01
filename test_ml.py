"""
Quick smoke-test for the ML modules.
Run with: python test_ml.py
"""
import os
import sys
import django

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "civicsphere.settings")
django.setup()

from ml.classifier import classify
from ml.technician import assign_technician
from ml.work_order import generate_work_order
from ml.stubs import check_duplicate, validate_image

TESTS = [
    ("water pipe burst near block 4",          "Water"),
    ("garbage not collected for a week",        "Garbage"),
    ("pothole on road caused accident",         "Road"),
    ("power cut since last night",              "Electricity"),
    ("drain blocked near market causing smell", "Sewage"),
    ("stray dogs menace in locality",           "Other"),
]

print("\n── Classifier ──────────────────────────────────────────────")
all_ok = True
for text, expected in TESTS:
    result = classify(text)
    ok = result == expected
    if not ok:
        all_ok = False
    status = "✓" if ok else "✗"
    print(f"  {status} [{text[:38]:38s}] → {result:15s} (expected {expected})")

print("\n── Technician Assignment ───────────────────────────────────")
for cat in ["Water", "Garbage", "Electricity", "Road", "Sewage", "Other"]:
    t = assign_technician(cat)
    print(f"  {cat:12s} → {t['name']} ({t['type']})")

print("\n── Work Order (sample) ─────────────────────────────────────")
wo = generate_work_order(
    category="Water",
    description="Water pipe burst near block 4 causing flooding on main street.",
    technician=assign_technician("Water"),
    complaint_id="test-uuid-1234",
)
print(wo[:600])

print("\n── Stubs ───────────────────────────────────────────────────")
print("  Duplicate check:", check_duplicate("some complaint text"))
print("  Image validate: ", validate_image("nonexistent.jpg"))

print(f"\n{'All classifier tests PASSED' if all_ok else 'Some tests FAILED'} ✓")
