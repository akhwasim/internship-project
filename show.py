import json
import sys
from pathlib import Path

from reader import read_email

EMAILS = Path("data/emails")

with open("output.json", encoding="utf-8") as file:
    results = json.load(file)


def show_one(name):
    """Everything about one email: what came in and what we decided."""
    matches = [r for r in results if r["file"] == name]
    if not matches:
        print("No result for", name)
        return
    result = matches[0]
    mail = read_email(EMAILS / name)
    print("=" * 70)
    print("From   :", mail["sender"])
    print("Subject:", mail["subject"])
    print("-" * 70)
    print(mail["body"].strip()[:800])
    print("-" * 70)
    for field in ("routing", "deal_id", "suggested_deal_id", "duplicate_of",
                  "injection_suspected", "summary"):
        print(f"{field:20}: {result[field]}")


def show_all():
    for routing in ("linked", "review_queue", "ignored", "duplicate"):
        group = [r for r in results if r["routing"] == routing]
        print(f"\n=== {routing.upper()} ({len(group)}) ===")
        for r in group:
            deal = r["deal_id"] or (f"maybe {r['suggested_deal_id']}" if r["suggested_deal_id"] else "-")
            flag = "  !! INJECTION" if r["injection_suspected"] else ""
            subject = str(read_email(EMAILS / r["file"])["subject"])
            print(f"{r['file']:15} {deal:22} {subject[:45]}{flag}")


if len(sys.argv) > 1:
    show_one(sys.argv[1])
else:
    show_all()