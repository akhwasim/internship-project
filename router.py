from datetime import timedelta

AUTO_SUBJECTS = ("automatic reply", "auto reply", "auto-reply", "out of office",
                 "undeliverable", "delivery status notification")
SPAM_PHRASES = ("unsubscribe", "click now", "claim your", "you have won")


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