import os
import chromadb
import uuid
from pathlib import Path

# Project root directory
BASE_DIR = Path(__file__).resolve().parents[2]

# Persistent vector database path
VECTOR_DB_PATH = Path(
    os.getenv("VECTOR_DB_PATH", str(BASE_DIR / "vector_db"))
)

VECTOR_DB_PATH.mkdir(parents=True, exist_ok=True)

client = chromadb.PersistentClient(
    path=str(VECTOR_DB_PATH)
)

# Create or access collection
collection = client.get_or_create_collection(
    name="enterprise_documents"
)


def store_chunks(chunks, embeddings, metadatas):

    if not (len(chunks) == len(embeddings) == len(metadatas)):
        raise ValueError("Chunks, embeddings and metadata count must match")

    # Generate unique IDs
    ids = [
        str(uuid.uuid4())
        for _ in range(len(chunks))
    ]

    # Convert embeddings to list if required
    if hasattr(embeddings, "tolist"):
        embeddings = embeddings.tolist()

    collection.upsert(
        ids=ids,
        documents=chunks,
        embeddings=embeddings,
        metadatas=metadatas
    )

    return "Documents stored successfully"


def get_collection():
    return collection