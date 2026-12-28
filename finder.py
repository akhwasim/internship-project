import re

ID_PATTERN = re.compile(
    r"(?:CHR[\s_-]*DEAL|DEAL[\s_-]*ID)[\s_:#-]*(?:CHR[\s_-]*DEAL[\s_:#-]*)?(\d{1,4})(?!\d)",
    re.IGNORECASE,
)


def find_deal_ids(text):
    found = []
    for number in ID_PATTERN.findall(str(text or "")):
        deal_id = f"CHR-DEAL-{int(number):04d}"
        if deal_id not in found:
            found.append(deal_id)
    return found