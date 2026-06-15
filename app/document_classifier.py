
import re


def _classify_line(line):

    words = line.split()

    if len(words) == 0:
        return "other"

    # ---------------- Numeric ----------------

    numeric_count = sum(
        1
        for w in words
        if re.fullmatch(r"-?\d+(\.\d+)?", w)
    )

    # ---------------- Date ----------------

    date_count = sum(
        1
        for w in words
        if re.fullmatch(r"\d{1,4}[/-]\d{1,2}[/-]\d{2,4}", w)
    )

    # ---------------- Alpha ----------------

    alpha_count = sum(
        1
        for w in words
        if re.fullmatch(r"[A-Za-z\u0900-\u097F]+", w)
    )

    # ---------------- Mixed IDs ----------------

    mixed_count = sum(
        1
        for w in words
        if (
            any(c.isalpha() for c in w)
            and any(c.isdigit() for c in w)
        )
    )

    # ---------------- Density ----------------

    token_count = len(words)

    numeric_density = numeric_count / token_count

    mixed_density = mixed_count / token_count

    # ---------- Table Style 1 ----------

    if token_count >= 5 and numeric_density >= 0.25:
        return "table"

    # ---------- Table Style 2 ----------

    if (
        token_count >= 5
        and (
            numeric_count
            + mixed_count
            + date_count
        ) >= 3
    ):
        return "table"

    # ---------- Table Style 3 ----------

    if (
        token_count >= 8
        and mixed_density >= 0.20
    ):
        return "table"

    # ---------- Prose ----------

    if alpha_count >= 5 and numeric_count <= 1:
        return "prose"

    return "other"


def _score_page(text):

    lines = [

        l.strip()

        for l in text.split("\n")

        if l.strip()

    ]

    table_lines = 0
    prose_lines = 0

    short_lines = 0

    mixed_lines = 0

    for line in lines[:300]:

        result = _classify_line(line)

        if result == "table":
            table_lines += 1

        elif result == "prose":
            prose_lines += 1

        words = line.split()

        if len(words) <= 2:
            short_lines += 1

        if len(words) == 1:

            token = words[0]

            if (
                any(c.isalpha() for c in token)
                and any(c.isdigit() for c in token)
            ):

                mixed_lines += 1

    # PDF extracted cell-by-cell

    if len(lines) > 150:

        short_ratio = short_lines / len(lines)

        mixed_ratio = mixed_lines / len(lines)

        if short_ratio >= 0.60 and mixed_ratio >= 0.15:

            table_lines += 100

    return table_lines, prose_lines, len(lines)


def detect_document_type(
    text=None,
    extracted_pages=None
):

    if extracted_pages is not None:

        pages = extracted_pages

        if len(pages) > 20:

            step = max(
                1,
                len(pages) // 20
            )

            pages = pages[::step][:20]

        total_table = 0
        total_prose = 0

        for page in pages:

            table_lines, prose_lines, total = _score_page(
                page["text"]
            )

            total_table += table_lines

            total_prose += prose_lines

        if total_table > total_prose:

            return "table"

        return "text"

    if text is None:

        return "text"

    table_lines, prose_lines, total = _score_page(
        text
    )

    if table_lines > prose_lines:

        return "table"

    return "text"
