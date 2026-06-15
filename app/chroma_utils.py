import chromadb
import re
import json

client = chromadb.PersistentClient(
    path="chroma_db"
)

collection = client.get_or_create_collection(
    name="books"
)


def store_chunks(
    chunks,
    embeddings,
    file_name,
    document_type,
    schema=None
):

    ids = []
    documents = []
    metadatas = []

    for index, chunk in enumerate(chunks):

        ids.append(
            f"{file_name}_{index}"
        )

        documents.append(
            chunk["chunk_text"]
        )

        metadata = {

            "page_number":
            chunk["page_number"],

            "file_name":
            file_name,

            "document_type":
            document_type

        }

        if schema is not None:

            metadata["schema"] = str(schema)

        else:

            metadata["schema"] = ""

        metadatas.append(
            metadata
        )

    # ---------------- Batch Store ----------------

    embedding_list = embeddings.tolist()

    batch_size = 5000

    for start in range(

        0,

        len(ids),

        batch_size

    ):

        end = start + batch_size

        collection.add(

            ids=ids[start:end],

            documents=documents[start:end],

            embeddings=embedding_list[start:end],

            metadatas=metadatas[start:end]

        )

    print("\n========== STORE ==========")

    print("Stored File :", file_name)

    print("Document Type :", document_type)

    print("Total Chunks :", len(documents))

    print("Total Batches :", (len(ids) + batch_size - 1) // batch_size)
    
    
def search_chunks(query_embedding, file_name):

    results = collection.query(

        query_embeddings=[
            query_embedding.tolist()
        ],

        n_results=5,

        where={
            "file_name": file_name
        },

        include=[
            "documents",
            "metadatas",
            "distances"
        ]
    )

    print("\nDistances:")

    print(results["distances"][0])

    # ---------------- Dynamic Threshold ----------------

    best_distance = results["distances"][0][0]

    threshold = best_distance + 0.20

    print(
        "Threshold =",
        threshold
    )

    filtered_documents = []
    filtered_metadatas = []
    filtered_distances = []

    for doc, meta, dist in zip(

        results["documents"][0],

        results["metadatas"][0],

        results["distances"][0]

    ):

        if dist <= threshold:

            filtered_documents.append(
                doc
            )

            filtered_metadatas.append(
                meta
            )

            filtered_distances.append(
                dist
            )

    # Safety fallback
    if len(filtered_documents) == 0:

        filtered_documents = results["documents"][0]

        filtered_metadatas = results["metadatas"][0]

        filtered_distances = results["distances"][0]

    results["documents"] = [
        filtered_documents
    ]

    results["metadatas"] = [
        filtered_metadatas
    ]

    results["distances"] = [
        filtered_distances
    ]

    document_type = None
    schema = None

    if len(filtered_metadatas) > 0:

        metadata = filtered_metadatas[0]

        document_type = metadata.get(
            "document_type"
        )

        schema = metadata.get(
            "schema"
        )

        if schema:

            try:

                schema = json.loads(
                    schema.replace(
                        "'",
                        "\""
                    )
                )

            except:

                schema = None

    results["document_type"] = document_type

    results["schema"] = schema

    return results

import re
import json


import json
import re


def keyword_search(file_name, keyword):

    data = collection.get(

        where={
            "file_name": file_name
        },

        include=[
            "documents",
            "metadatas"
        ]

    )

    matched_documents = []
    matched_metadatas = []

    keyword = keyword.lower().strip()

    query_words = [

        w

        for w in re.findall(

            r"[a-zA-Z0-9]+",

            keyword

        )

        if len(w) > 1

    ]

    for document, metadata in zip(

        data["documents"],

        data["metadatas"]

    ):

        doc = document.lower()

        score = 0

        # exact phrase

        if keyword and keyword in doc:

            score += 100

        # token overlap

        for word in query_words:

            if word in doc:

                score += 10

        if score > 0:

            matched_documents.append(

                document

            )

            matched_metadatas.append(

                metadata

            )

    document_type = None

    schema = None

    if matched_metadatas:

        document_type = matched_metadatas[0].get(

            "document_type"

        )

        schema = matched_metadatas[0].get(

            "schema"

        )

        if schema:

            try:

                schema = json.loads(

                    schema.replace(

                        "'",

                        "\""

                    )

                )

            except:

                schema = None

    return {

        "documents": matched_documents,

        "metadatas": matched_metadatas,

        "document_type": document_type,

        "schema": schema

    }
    
def get_document_type(file_name):

    data = collection.get(

        where={
            "file_name": file_name
        },

        include=[
            "metadatas"
        ]
    )

    if len(data["metadatas"]) == 0:

        return None

    for metadata in data["metadatas"]:

        document_type = metadata.get(
            "document_type"
        )

        if document_type:

            return document_type

    return None

def delete_file(file_name):

    collection.delete(
        where={
            "file_name": file_name
        }
    )
