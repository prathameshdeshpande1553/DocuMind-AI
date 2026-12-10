from backend.routes.search import router as search_router
from fastapi import FastAPI

from backend.routes.upload import router as upload_router
from backend.routes.chat import router as chat_router

app = FastAPI(
    title="DocuMind AI",
    description="AI Document Intelligence & Enterprise Knowledge Assistant",
    version="1.0.0"
)


@app.get("/")
def home():
    return {
        "message": "Welcome to DocuMind AI",
        "status": "Backend is running successfully"
    }


@app.get("/health")
def health():
    return {
        "status": "healthy"
    }


# Register API routes
app.include_router(upload_router, tags=["Document Upload"])
app.include_router(chat_router, tags=["AI Chat"])
app.include_router(search_router, tags=["Document Search"])