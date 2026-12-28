import re
from html import unescape

HIDDEN_HTML = re.compile(
    r"<(\w+)\b[^>]*(?:display\s*:\s*none|visibility\s*:\s*hidden)[^>]*>.*?</\1>",
    re.IGNORECASE | re.DOTALL,
)
FOOTER_STARTS = ("this e-mail and any attachments", "this email and any attachments", "disclaimer:")
FORWARD_STARTS = ("_____", "-----original message", "---------- forwarded message",
                  "begin forwarded message")


def html_to_text(text):
    if "<html" not in text.lower() and "<p>" not in text.lower():
        return text
    text = re.sub(r"<!--.*?-->", "", text, flags=re.DOTALL)
    text = HIDDEN_HTML.sub("", text)
    text = re.sub(r"</(p|div|tr)>|<br\s*/?>", "\n", text, flags=re.IGNORECASE)
    text = re.sub(r"<[^>]+>", " ", text)
    return unescape(text)


def get_new_text(body):
    lines = html_to_text(body).splitlines()
    new_lines = []

    for number, line in enumerate(lines):
        clean = line.strip()
        lower = clean.lower()
        next_lines = " ".join(lines[number + 1:number + 4]).lower()

        # A forward starts here: everything below is old
        if lower.startswith(FORWARD_STARTS):
            break
        if lower.startswith("from:") and ("sent:" in next_lines or "subject:" in next_lines):
            break

        # Signature line or legal footer
        if clean == "--" or lower.startswith(FOOTER_STARTS):
            break

        # Quoted lines
        if clean.startswith(">") or (lower.startswith("on ") and lower.endswith("wrote:")):
            continue

        new_lines.append(clean)

    return "\n".join(new_lines).strip()