from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

from backend.rag.embeddings import create_embeddings
from backend.rag.vector_store import get_collection

router = APIRouter()


class SearchRequest(BaseModel):
    query: str


@router.post("/search")
async def search_documents(data: SearchRequest):

    try:

        query = data.query.strip()

        if not query:
            raise HTTPException(
                status_code=400,
                detail="Search query cannot be empty"
            )

        collection = get_collection()

        total_chunks = collection.count()

        if total_chunks == 0:
            return {
                "query": query,
                "total_results": 0,
                "results": []
            }

        query_embedding = create_embeddings([query])

        results = collection.query(
            query_embeddings=query_embedding.tolist(),
            n_results=min(5, total_chunks)
        )

        documents = results["documents"][0]
        metadatas = results["metadatas"][0]
        distances = results["distances"][0]

        search_results = []

        seen_chunks = set()

        for document, metadata, distance in zip(
            documents, metadatas, distances
        ):

            if document in seen_chunks:
                continue

            seen_chunks.add(document)

            search_results.append({
                "content": document,
                "source": metadata.get("source", "Unknown"),
                "page": metadata.get("page", "Unknown"),
                "distance": round(float(distance), 4)
            })

        return {
            "query": query,
            "total_results": len(search_results),
            "results": search_results
        }

    except HTTPException:
        raise

    except Exception as e:

        raise HTTPException(
            status_code=500,
            detail=str(e)
        )