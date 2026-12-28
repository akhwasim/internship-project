from pathlib import Path
from reader import read_email
from router import is_ignored, find_duplicate
from finder import find_deal_ids
from cleaner import get_new_text

email_folder = Path("data/emails")
email_files = list(email_folder.glob("*.eml"))

print("Emails found:", len(email_files))

mails = []
for path in email_files:
    mails.append(read_email(path))

mails.sort(key=lambda mail: (mail["date"], mail["file"]))

seen = []
for mail in mails:
    original = find_duplicate(mail, seen)
    if original:
        print("DUPLICATE:", mail["file"], "is a copy of", original["file"])
        continue

    seen.append(mail)

    if is_ignored(mail):
        print("IGNORED:", mail["file"])

print()
for mail in seen:
    ids = find_deal_ids(get_new_text(mail["body"]) + "\n" + mail["pdf_text"])
    if ids:
        print(mail["file"], "body IDs:", ids)