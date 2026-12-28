from email import policy
from email.parser import BytesParser
from email.utils import parsedate_to_datetime


def read_email(path):
    with open(path, "rb") as file:
        message = BytesParser(policy=policy.default).parse(file)

    body_part = message.get_body(preferencelist=("plain", "html"))
    body = body_part.get_content() if body_part else ""

    attachments = []
    for part in message.walk():
        if part.get_filename():
            attachments.append((part.get_filename(), part.get_payload(decode=True)))

    return {
        "file": path.name,
        "message_id": str(message["Message-ID"]).strip() if message["Message-ID"] else None,
        "date": parsedate_to_datetime(message["Date"]),
        "sender": message["From"],
        "subject": message["Subject"],
        "body": body,
        "headers": message,
        "attachments": attachments,
    }