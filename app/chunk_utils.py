import re


def create_chunks(
    extracted_pages,
    document_type,
    chunk_size=200,
    chunk_overlap=50
):

    chunks = []

    # ---------------- TABLE ----------------

    if document_type == "table":

        for page in extracted_pages:

            lines = [

                line.strip()

                for line in page["text"].split("\n")

                if line.strip()

            ]

            for line in lines:

                words = line.split()

                # Skip empty lines

                if len(words) == 0:

                    continue

                # Skip very small fragments

                if len(words) < 2:

                    continue

                chunks.append({

                    "page_number": page["page_number"],

                    "chunk_text": line

                })

        return chunks

    # ---------------- TEXT ----------------

    for page in extracted_pages:

        words = page["text"].split()

        start = 0

        while start < len(words):

            end = start + chunk_size

            chunk = " ".join(

                words[start:end]

            )

            chunks.append({

                "page_number": page["page_number"],

                "chunk_text": chunk

            })

            start += (

                chunk_size -

                chunk_overlap

            )

    return chunks