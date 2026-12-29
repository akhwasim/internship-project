from email import policy
from email.parser import BytesParser
from email.utils import parsedate_to_datetime
from io import BytesIO
from pypdf import PdfReader
from datetime import datetime, timezone

def get_pdf_text(attachments):
    text = ""
    for name, data in attachments:
        if not name.lower().endswith(".pdf"):
            continue
        try:
            for page in PdfReader(BytesIO(data)).pages:
                text += (page.extract_text() or "") + "\n"
        except Exception:
            print("Warning: could not read PDF", name)
    return text

def get_text(part):
    try:
        return part.get_content()
    except (LookupError, UnicodeError):   # unknown or wrong character set
        return (part.get_payload(decode=True) or b"").decode("utf-8", errors="replace")


def get_date(message):
    try:
        date = parsedate_to_datetime(str(message["Date"]))
    except (TypeError, ValueError):       # missing or unreadable date
        return datetime(1970, 1, 1, tzinfo=timezone.utc)
    return date if date.tzinfo else date.replace(tzinfo=timezone.utc)

def read_email(path):
    with open(path, "rb") as file:
        message = BytesParser(policy=policy.default).parse(file)

    body_part = message.get_body(preferencelist=("plain", "html"))
    body = get_text(body_part) if body_part else ""

    all_text = ""
    for part in message.walk():
        if part.get_content_maintype() == "text" and not part.get_filename():
            all_text += get_text(part) + "\n"

    attachments = []
    for part in message.walk():
        if part.get_filename():
            attachments.append((part.get_filename(), part.get_payload(decode=True)))

    return {
        "file": path.name,
        "message_id": str(message["Message-ID"]).strip() if message["Message-ID"] else None,
        "date": get_date(message),
        "sender": message["From"],
        "subject": message["Subject"],
        "body": body,
        "headers": message,
        "attachments": attachments,
        "pdf_text": get_pdf_text(attachments),
        "all_text": all_text,
    }