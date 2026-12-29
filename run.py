import json
import re
import sys
from collections import Counter
from pathlib import Path
    
from reader import read_email
from router import is_ignored, find_duplicate, route
from injection import has_injection
from summary import summarise, stats


def main():
    # Command: python run.py <emails_folder> <deals_json> <output_json>
    args = sys.argv[1:] or ["data/emails", "data/deals.json", "output.json"]
    email_folder, deals_file, output_file = args

    with open(deals_file, encoding="utf-8") as file:
        deals = {deal["deal_id"]: deal for deal in json.load(file)}

    mails = [read_email(path) for path in Path(email_folder).glob("*.eml")]
    mails.sort(key=lambda mail: (mail["date"], mail["file"]))

    seen = []      # first copy of every email
    history = {}   # message_id -> result, used for threads and duplicates
    results = []

    for mail in mails:
        headers = mail["headers"]
        parents = re.findall(r"<[^>]+>", f"{headers['References'] or ''} {headers['In-Reply-To'] or ''}")
        known = [history[p] for p in parents if p in history]

        result = {
            "file": mail["file"],
            "message_id": mail["message_id"],
            "routing": "ignored",
            "deal_id": None,
            "suggested_deal_id": None,
            "duplicate_of": None,
            "thread_id": None,
            "summary": None,
            "injection_suspected": False,
        }

        original = find_duplicate(mail, seen)
        if original:
            first = history.get(original["message_id"], {})
            result["routing"] = "duplicate"
            result["duplicate_of"] = original["message_id"]
            result["deal_id"] = first.get("deal_id")
        else:
            seen.append(mail)
            if not is_ignored(mail):
                thread_deals = [k["deal_id"] for k in known if k["deal_id"]]
                thread_deal = thread_deals[-1] if thread_deals else None
                result.update(route(mail, deals, thread_deal))

                if known:
                    result["thread_id"] = known[0]["thread_id"]
                elif parents:
                    result["thread_id"] = parents[0]
                else:
                    result["thread_id"] = mail["message_id"] or f"nomsgid:{mail['file']}"

            if mail["message_id"]:
                history[mail["message_id"]] = result
        everything = f"{mail['subject']}\n{mail['all_text']}\n{mail['pdf_text']}"
        result["injection_suspected"] = has_injection(everything)

        if result["routing"] == "linked":
            result["summary"] = summarise(mail)

        results.append(result)

    with open(output_file, "w", encoding="utf-8") as file:
        json.dump(results, file, indent=2)

    print("Emails processed:", len(results))
    print(dict(Counter(r["routing"] for r in results)))
    print("Summaries:", stats)


if __name__ == "__main__":
    main()