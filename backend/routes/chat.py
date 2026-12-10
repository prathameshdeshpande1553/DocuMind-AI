from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

from backend.agent.graph import run_agent
from backend.redis_cache import (
    get_cached_answer,
    save_cached_answer
)

from database.connection import SessionLocal
from database.models import ChatHistory

router = APIRouter()


class ChatRequest(BaseModel):
    question: str


@router.post("/ask")
async def chat_with_documents(data: ChatRequest):

    try:
        # Validate Question
        if not data.question.strip():
            raise HTTPException(
                status_code=400,
                detail="Question cannot be empty"
            )

        # STEP 1: Check Redis Cache
        try:
            response = get_cached_answer(data.question)
        except Exception:
            response = None

        cache_hit = response is not None

        # STEP 2: Cache Miss - Execute RAG Pipeline
        if not cache_hit:

            response = run_agent(data.question)

            # STEP 3: Save Answer in Redis
            try:
                save_cached_answer(
                    data.question,
                    response
                )
            except Exception:
                pass

        # STEP 4: Prepare Response
        response_payload = (
            dict(response)
            if isinstance(response, dict)
            else {
                "answer": str(response)
            }
        )

        response_payload["cache_status"] = (
            "HIT" if cache_hit else "MISS"
        )

        # STEP 5: Extract Answer
        answer_text = response_payload.get(
            "answer",
            str(response_payload)
        )

        # STEP 6: Save Chat in PostgreSQL
        db = SessionLocal()

        try:
            chat = ChatHistory(
                question=data.question,
                answer=answer_text
            )

            db.add(chat)
            db.commit()

        except Exception:
            db.rollback()
            raise

        finally:
            db.close()

        return response_payload

    except HTTPException:
        raise

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=str(e)
        )


# ---------------- CHAT HISTORY ----------------

@router.get("/chat-history")
async def get_chat_history():

    db = SessionLocal()

    try:
        chats = db.query(ChatHistory).order_by(
            ChatHistory.id.desc()
        ).all()

        return {
            "total_chats": len(chats),
            "chat_history": [
                {
                    "id": chat.id,
                    "question": chat.question,
                    "answer": chat.answer,
                    "created_at": chat.created_at
                }
                for chat in chats
            ]
        }

    finally:
        db.close()