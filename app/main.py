from fastapi import FastAPI, UploadFile, File
from app.pdf_utils import extract_pdf_text
from app.chunk_utils import create_chunks
from app.embedding_utils import generate_embeddings
from app.chroma_utils import store_chunks
from app.embedding_utils import generate_query_embedding
from app.chroma_utils import search_chunks
from app.groq_utils import generate_answer
from app.chroma_utils import keyword_search
from app.document_classifier import detect_document_type
from app.schema_detector import extract_header
from app.groq_utils import (generate_answer, generate_schema)
from app.parser_schema import (validate_schema)
from app.chroma_utils import (get_document_type)
from app.chroma_utils import delete_file
from app.parser_schema import match_column
from app.query_utils import extract_search_keyword
from app.structured_engine import structured_answer

app = FastAPI()

@app.get("/")
def home():
    return {"message": "Book RAG API Running"}


@app.post("/debug-pdf")
async def debug_pdf(file: UploadFile = File(...)):
    """
    Upload a PDF and see exactly what fitz extracts from the first 3 pages.
    Use this to understand why detection fails before fixing the classifier.
    """
    file_path = f"uploads/{file.filename}"
    with open(file_path, "wb") as f:
        f.write(await file.read())

    extracted_data = extract_pdf_text(file_path)

    debug_pages = []
    for page in extracted_data[:3]:
        lines = page["text"].split("\n")
        debug_pages.append({
            "page_number": page["page_number"],
            "total_lines": len(lines),
            "lines": lines[:40]   # first 40 lines only
        })

    return {
        "file_name": file.filename,
        "total_pages": len(extracted_data),
        "sample_pages": debug_pages
    }




@app.post("/upload-and-index")
async def upload_and_index(
    file: UploadFile = File(...)
):

    delete_file(file.filename)

    file_path = f"uploads/{file.filename}"

    with open(file_path, "wb") as pdf_file:

        pdf_file.write(
            await file.read()
        )

    # ---------------- Extract ----------------

    extracted_data = extract_pdf_text(
        file_path
    )

    # ---------------- Detect ----------------

    document_type = detect_document_type(
        extracted_pages=extracted_data
    )

    print("\nDetected Document Type :", document_type)

    final_schema = None

    # ---------------- TABLE ----------------

    if document_type == "table":

        header = extract_header(
            extracted_data
        )

        print("\nHEADER\n")

        print(header)

        # header missing

        if not header.strip():

            print(
                "Header not found."
            )

            document_type = "text"

        else:

            temp_chunks = create_chunks(

                extracted_data,

                "table"

            )

            # no chunks

            if len(temp_chunks) == 0:

                document_type = "text"

            else:

                # ---------------- choose first data row ----------------

                sample_row = None

                for chunk in temp_chunks:

                    row = chunk["chunk_text"]

                    words = row.split()

                    signal = 0

                    for word in words:

                        if any(
                            c.isdigit()
                            for c in word
                        ):

                            signal += 1

                    if signal >= 2:

                        sample_row = row

                        break

                if sample_row is None:

                    sample_row = temp_chunks[0][
                        "chunk_text"
                    ]

                print("\nSAMPLE ROW\n")

                print(sample_row)

                schema = generate_schema(

                    header,

                    sample_row

                )

                print("\nRAW SCHEMA\n")

                print(schema)

                final_schema = validate_schema(

                    schema,

                    header,

                    sample_row

                )

                if final_schema is None:

                    print(
                        "\nSchema validation failed."
                    )

                    document_type = "text"

                else:

                    print(
                        "\nFINAL SCHEMA\n"
                    )

                    print(final_schema)

    # ---------------- CHUNKS ----------------

    chunks = create_chunks(

        extracted_data,

        document_type

    )

    print("\nTotal Chunks :", len(chunks))

    if len(chunks):

        print("\nFIRST CHUNK\n")

        print(chunks[0])

    # ---------------- EMBEDDINGS ----------------

    embeddings = generate_embeddings(
        chunks
    )

    # ---------------- STORE ----------------

    store_chunks(

        chunks,

        embeddings,

        file.filename,

        document_type,

        final_schema

    )

    return {

        "message":
        "PDF uploaded and indexed successfully",

        "file_name":
        file.filename,

        "total_pages":
        len(extracted_data),

        "total_chunks":
        len(chunks),

        "document_type":
        document_type,

        "schema":
        final_schema

    }


@app.get("/search")
def search(file_name: str, query: str):

    document_type = get_document_type(
        file_name
    )

    matched_column = None
    matched_row = None
    final_answer = None

    # ---------------- TABLE ----------------

    if document_type == "table":
        search_keyword = extract_search_keyword(
            query
        )
        results = keyword_search(
            file_name,
            search_keyword
        )
        if results["schema"] is not None:
            matched_column = match_column(
                query,
                results["schema"]
            )

        if len(results["documents"]) > 0:
            matched_row = results["documents"][0]
        if (
            matched_row
            and results["schema"]
        ):
            final_answer = structured_answer(
                query,
                matched_row,
                results["schema"]
            )
    # ---------------- TEXT ----------------
    else:
        query_embedding = generate_query_embedding(
            query
        )
        results = search_chunks(
            query_embedding,
            file_name
        )
    return {
        "query":query,
        "document_type":document_type,
        "schema":results.get("schema"),
        "matched_column":matched_column,
        "retrieved_pages":results["metadatas"][0],
        "matched_row":matched_row,
        "final_answer":final_answer,
        "results":results["documents"][0]
    }

@app.get("/ask")
def ask(file_name: str, question: str):
    document_type = get_document_type(
        file_name
    )
    print(
        "\nDOCUMENT TYPE:",
        document_type
    )
    # ---------------- TABLE PDF ----------------

    if document_type == "table":
        search_keyword = extract_search_keyword(
            question
        )
        results = keyword_search(
            file_name,
            search_keyword
        )
        documents = results["documents"]
        metadatas = results["metadatas"]
        schema = results["schema"]
        if len(documents) == 0:
            return {
                "question": question,
                "retrieved_pages": [],
                "answer": "No matching record found."
            }
        matched_row = documents[0]
        answer = structured_answer(
            question,
            matched_row,
            schema
        )
        return {
            "question": question,
            "retrieved_pages": metadatas,
            "retrieved_row": matched_row,
            "answer": answer
        }
    # ---------------- TEXT PDF ----------------
    elif document_type == "text":
        query_embedding = generate_query_embedding(
            question
        )
        results = search_chunks(
            query_embedding,
            file_name
        )
        documents = results["documents"][0]
        metadatas = results["metadatas"][0]
        if len(documents) == 0:
            return {
                "question": question,
                "retrieved_pages": [],
                "answer": "Information not found in the provided document."
            }
        # sirf top 3 chunks LLM ko bhejo
        context = "\n\n".join(
            documents[:3]
        )
        answer = generate_answer(
            context,
            question,
            document_type="text"
        )
        return {
            "question": question,
            "retrieved_pages": metadatas[:3],
            "answer": answer
        }
    # ---------------- UNKNOWN DOCUMENT ----------------
    return {
        "question": question,
        "retrieved_pages": [],
        "answer": "Unsupported document type."
    }


if __name__ == "__main__":
    pass