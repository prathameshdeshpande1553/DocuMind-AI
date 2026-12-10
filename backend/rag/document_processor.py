import os

from backend.rag.pdf_loader import extract_text
from backend.rag.text_splitter import splitter
from backend.rag.embeddings import create_embeddings
from backend.rag.vector_store import store_chunks


def process_document(pdf_path, document_id):

    # Step 1: Extract text from PDF
    pages = extract_text(pdf_path)

    all_chunks = []
    all_metadatas = []

    # Step 2: Split each page into chunks
    for page_data in pages:

        text = page_data["text"]
        page_number = page_data["page"]

        chunks = splitter.split_text(text)

        # Step 3: Store chunks and metadata
        for chunk in chunks:

            all_chunks.append(chunk)

            all_metadatas.append({
        "source": os.path.basename(pdf_path),
        "page": page_number,
        "document_id": document_id
})

    if not all_chunks:
        return {
            "message": "No readable text found in PDF.",
            "total_chunks": 0
        }

    # Step 4: Generate embeddings
    embeddings = create_embeddings(all_chunks)

    # Step 5: Store chunks in ChromaDB
    result = store_chunks(
        all_chunks,
        embeddings,
        all_metadatas
    )

    # Step 6: Return actual chunk count
    return {
        "message": result,
        "total_chunks": len(all_chunks)
    }