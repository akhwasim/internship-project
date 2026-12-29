import re
from datetime import timedelta
from cleaner import get_new_text
from finder import find_deal_ids
from injection import remove_injection

AUTO_SUBJECTS = ("automatic reply", "auto reply", "auto-reply", "out of office",
                 "undeliverable", "delivery status notification")
SPAM_PHRASES = ("unsubscribe here", "to unsubscribe", "click now", "claim your", "you have won")


def is_ignored(mail):
    headers = mail["headers"]
    subject = str(mail["subject"] or "").lower()
    sender = str(mail["sender"] or "").lower()
    body = mail["body"].lower()

    # 1. Headers that machines add
    if str(headers["Auto-Submitted"] or "no").lower() != "no":
        return True
    if str(headers["Precedence"] or "").lower() in ("bulk", "junk", "auto_reply"):
        return True
    if headers["List-Unsubscribe"]:
        return True

    # 2. Bounces
    if "mailer-daemon" in sender or "postmaster@" in sender:
        return True

    # 3. Subject of an automatic reply
    if subject.startswith(AUTO_SUBJECTS):
        return True

    # 4. Newsletter or spam wording
    for phrase in SPAM_PHRASES:
        if phrase in subject or phrase in body:
            return True

    return False



def find_duplicate(mail, earlier_mails):
    for old in earlier_mails:
        if mail["message_id"] and mail["message_id"] == old["message_id"]:
            return old

        same_content = (
            str(mail["sender"]) == str(old["sender"])
            and str(mail["subject"]) == str(old["subject"])
            and mail["body"].strip() == old["body"].strip()
            and mail["attachments"] == old["attachments"]
        )
        if same_content and mail["date"] - old["date"] <= timedelta(minutes=10):
            return old

    return None


def find_companies(text, deals):
    found = []
    for deal_id, deal in deals.items():
        short_name = deal["company"].split()[0]
        if re.search(rf"\b{re.escape(short_name)}\b", text, re.IGNORECASE):
            found.append(deal_id)
    return found


def is_known_sender(sender, deal):
    domain = str(sender).split("@")[-1].strip(" >").lower()
    allowed = [d.lower() for d in deal["known_domains"]] + ["charantra.example"]
    return domain in allowed


def linked(deal_id):
    return {"routing": "linked", "deal_id": deal_id, "suggested_deal_id": None}


def review(suggested=None):
    return {"routing": "review_queue", "deal_id": None, "suggested_deal_id": suggested}


def route(mail, deals, thread_deal):
    new_text = remove_injection(get_new_text(mail["body"]) + "\n\n" + mail["pdf_text"])
    subject = str(mail["subject"] or "")
    subject_ids = find_deal_ids(subject)
    body_ids = find_deal_ids(new_text)
    companies = find_companies(subject + "\n" + new_text, deals)
    only_company = companies[0] if len(companies) == 1 else None

    # A reply that names a different ID in its own text: the new ID wins
    new_in_reply = thread_deal and body_ids and body_ids != subject_ids

    # 1. Deal ID in the subject
    if subject_ids and not new_in_reply:
        if len(subject_ids) > 1:
            return review()
        tagged = subject_ids[0]
        if tagged not in deals:
            return review(only_company)
        in_body = find_companies(new_text, deals)
        if in_body and tagged not in in_body:
            return review(in_body[0] if len(in_body) == 1 else None)
        return linked(tagged)

    # 2. Deal ID in the new text
    if body_ids:
        if len(body_ids) > 1 or body_ids[0] not in deals:
            return review(only_company)
        if is_known_sender(mail["sender"], deals[body_ids[0]]):
            return linked(body_ids[0])
        return review(body_ids[0])

    # 3. Same thread as a linked email
    if thread_deal:
        return linked(thread_deal)

    # 4. Not sure: a person checks
    return review(only_company)