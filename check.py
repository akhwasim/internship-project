import json

with open("data/dev_labels.json", encoding="utf-8") as file:
    labels = json.load(file)
with open("output.json", encoding="utf-8") as file:
    results = json.load(file)

# our field name -> name used in dev_labels.json
FIELDS = {
    "routing": "routing",
    "deal_id": "deal_id",
    "suggested_deal_id": "suggested_deal_id",
    "thread_id": "thread_root",
    "injection_suspected": "injection",
}

mistakes = {field: 0 for field in FIELDS}

for result in results:
    label = labels[result["file"]]
    for ours, theirs in FIELDS.items():
        got = result[ours]
        expected = label[theirs]
        # both mean "no Message ID", they are only written differently
        if str(got).startswith("nomsgid") and str(expected).startswith("nomsgid"):
            continue
        if got != expected:
            mistakes[ours] += 1
            print(result["file"], ours, "| got:", got, "| expected:", expected)

print()
for field, count in mistakes.items():
    print(f"{field}: {len(results) - count}/{len(results)}")