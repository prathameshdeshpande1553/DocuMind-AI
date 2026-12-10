from backend.rag.embeddings import create_embeddings
from backend.rag.vector_store import get_collection
from backend.rag.llm import generate_answer


def ask_question(question):

    # Step 1: Convert question into embedding
    question_embedding = create_embeddings([question])

    # Step 2: Access ChromaDB collection
    collection = get_collection()

    # Step 3: Retrieve relevant chunks
    results = collection.query(
        query_embeddings=question_embedding.tolist(),
        n_results=3
    )

    # Step 4: Extract retrieved documents
    documents = results["documents"][0]
    metadatas = results["metadatas"][0]

    # Step 5: Check document availability
    if not documents:
        return {
            "question": question,
            "answer": "No relevant information found in uploaded documents.",
            "sources": []
        }

    # Step 6: Prepare context
    context = "\n\n".join(documents)

    # Step 7: Generate answer using Groq
    answer = generate_answer(
        question=question,
        context=context
    )

    # Step 8: Extract sources
    sources = []

    for metadata in metadatas:

        if metadata:

            source_info = {
                "document": metadata.get("source", "Unknown"),
                "page": metadata.get("page", "Unknown")
            }

            if source_info not in sources:
                sources.append(source_info)

    # Step 9: Return final response
    return {
        "question": question,
        "answer": answer,
        "sources": sources
    }