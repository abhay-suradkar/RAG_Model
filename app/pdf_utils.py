import fitz
from collections import defaultdict


def extract_pdf_text(pdf_path):

    pdf_document = fitz.open(pdf_path)

    all_pages_text = []

    for page_number in range(len(pdf_document)):

        page = pdf_document.load_page(page_number)

        words = page.get_text("words")

        rows = defaultdict(list)

        # group by y-coordinate
        for word in words:

            x0, y0, x1, y1, text, *_ = word

            y_key = round(y0)

            rows[y_key].append((x0, text))

        final_lines = []

        for y in sorted(rows.keys()):

            row = sorted(rows[y], key=lambda x: x[0])

            line = " ".join(

                token

                for _, token in row

            ).strip()

            if line:

                final_lines.append(line)

        all_pages_text.append({

            "page_number": page_number + 1,

            "text": "\n".join(final_lines)

        })

    pdf_document.close()

    return all_pages_text