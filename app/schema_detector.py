import re


def _is_data_row(line):
    """True if this line looks like a table data row."""
    words = line.split()
    if len(words) < 3:
        return False

    numeric  = sum(1 for w in words if re.fullmatch(r"-?\d+(\.\d+)?", w))
    date_    = sum(1 for w in words if re.fullmatch(r"\d{1,4}[/-]\d{1,2}[/-]\d{2,4}", w))
    id_like  = sum(1 for w in words if re.fullmatch(r"[A-Z]{2,}-\d{4}-\d+", w))

    return (numeric >= 2) or (date_ >= 1 and (numeric >= 1 or id_like >= 1))


def _is_header_line(line):
    """True if the line looks like a column header (words only, no numbers)."""
    words = line.split()
    if len(words) < 2:
        return False
    numeric = sum(1 for w in words if re.fullmatch(r"\d+(\.\d+)?", w))
    alpha   = sum(1 for w in words if re.fullmatch(r"[A-Za-z/().\-]+", w))
    return alpha >= 2 and numeric == 0


def extract_header(extracted_pages):

    if not extracted_pages:
        return ""

    lines = [

        l.strip()

        for l in extracted_pages[0]["text"].split("\n")

        if l.strip()

    ]

    header = []

    for line in lines:

        if re.search(r"\d", line):
            break

        header.append(line)

        if len(header) >= 20:
            break

    return " | ".join(header)