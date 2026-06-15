from sentence_transformers import SentenceTransformer
import time

model = SentenceTransformer(
    "all-MiniLM-L6-v2"
)

def generate_embeddings(chunks):

    texts = [
        chunk["chunk_text"]
        for chunk in chunks
    ]

    start = time.time()
    
    embeddings = model.encode(
    texts,
    batch_size=64,
    show_progress_bar=True
    )

    print(
        "Embedding Time:",
        time.time() - start
    )
    
    return embeddings

def generate_query_embedding(query):

    embedding = model.encode(query)

    return embedding