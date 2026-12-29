from email import policy
from email.parser import BytesParser
from email.utils import parsedate_to_datetime
from io import BytesIO
from pypdf import PdfReader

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

def read_email(path):
    with open(path, "rb") as file:
        message = BytesParser(policy=policy.default).parse(file)

    body_part = message.get_body(preferencelist=("plain", "html"))
    body = body_part.get_content() if body_part else ""

    all_text = ""
    for part in message.walk():
        if part.get_content_maintype() == "text" and not part.get_filename():
            all_text += part.get_content() + "\n"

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
        "pdf_text": get_pdf_text(attachments),
        "all_text": all_text,
    }