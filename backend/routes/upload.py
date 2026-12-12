import os
import shutil

from pathlib import Path

from fastapi import APIRouter, UploadFile, File, HTTPException
from pydantic import BaseModel

from backend.rag.document_processor import process_document
from backend.rag.vector_store import get_collection

from database.connection import SessionLocal
from database.models import Document


router = APIRouter()


class DocumentUpdate(BaseModel):
    filename: str


# --------------------------------
# Project Directory
# --------------------------------

BASE_DIR = Path(__file__).resolve().parents[2]

UPLOAD_DIR = Path(
    os.getenv("UPLOAD_DIR", str(BASE_DIR / "documents"))
)

UPLOAD_DIR.mkdir(parents=True, exist_ok=True)


# --------------------------------
# API 1: Upload PDF
# --------------------------------

@router.post("/upload")
async def upload_document(file: UploadFile = File(...)):

    if not file.filename or not file.filename.lower().endswith(".pdf"):
        raise HTTPException(
            status_code=400,
            detail="Only PDF files are allowed"
        )

    filename = os.path.basename(file.filename)
    file_path = UPLOAD_DIR / filename

    try:

        # Step 1: Save PDF
        with open(file_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)

        # Step 2: Connect PostgreSQL
        db = SessionLocal()

        try:

            # Step 3: Create document record
            document = Document(
                filename=filename,
                file_path=str(file_path),
                total_chunks=0
            )

            db.add(document)

            # Generate document ID
            db.flush()

            # Step 4: Process PDF
            result = process_document(
                str(file_path),
                document.id
            )

            # Step 5: Update chunk count
            document.total_chunks = result.get(
                "total_chunks", 0
            )

            # Step 6: Save changes
            db.commit()

        except Exception:
            db.rollback()
            raise

        finally:
            db.close()

        # Step 7: Return response
        return {
            "message": "Document uploaded successfully",
            "filename": filename,
            "status": result.get("message"),
            "total_chunks": result.get("total_chunks", 0)
        }

    except HTTPException:
        raise

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=str(e)
        )

    finally:
        await file.close()


# --------------------------------
# API 2: Get All Documents
# --------------------------------

@router.get("/documents")
async def get_documents():

    db = SessionLocal()

    try:

        documents = db.query(Document).order_by(
            Document.id.desc()
        ).all()

        return {
            "total_documents": len(documents),
            "documents": [
                {
                    "id": doc.id,
                    "filename": doc.filename,
                    "total_chunks": doc.total_chunks,
                    "uploaded_at": doc.uploaded_at
                }
                for doc in documents
            ]
        }

    finally:
        db.close()


# --------------------------------
# API 3: Delete Document
# --------------------------------

@router.delete("/documents/{document_id}")
async def delete_document(document_id: int):

    db = SessionLocal()

    try:

        # Step 1: Find document in PostgreSQL
        document = db.query(Document).filter(
            Document.id == document_id
        ).first()

        if not document:
            raise HTTPException(
                status_code=404,
                detail="Document not found"
            )

        # Store document details
        filename = document.filename
        file_path = Path(document.file_path)

        # Step 2: Delete chunks from ChromaDB
        collection = get_collection()

        collection.delete(
            where={"document_id": document_id}
        )

        # Step 3: Check duplicate file records
        other_documents = db.query(Document).filter(
            Document.file_path == document.file_path,
            Document.id != document_id
        ).count()

        # Step 4: Delete PostgreSQL record
        db.delete(document)
        db.commit()

        # Step 5: Delete PDF if no other record uses it
        if other_documents == 0 and file_path.exists():
            file_path.unlink()

        return {
            "message": "Document deleted successfully",
            "document_id": document_id,
            "filename": filename
        }

    except HTTPException:
        raise

    except Exception as e:
        db.rollback()

        raise HTTPException(
            status_code=500,
            detail=str(e)
        )

    finally:
        db.close()


# --------------------------------
# API 4: Update Document
# --------------------------------

@router.put("/documents/{document_id}")
async def update_document(
    document_id: int,
    data: DocumentUpdate
):

    db = SessionLocal()

    try:

        # Step 1: Find document
        document = db.query(Document).filter(
            Document.id == document_id
        ).first()

        if not document:
            raise HTTPException(
                status_code=404,
                detail="Document not found"
            )

        # Step 2: Validate filename
        new_filename = os.path.basename(
            data.filename.strip()
        )

        if not new_filename:
            raise HTTPException(
                status_code=400,
                detail="Filename cannot be empty"
            )

        if not new_filename.lower().endswith(".pdf"):
            raise HTTPException(
                status_code=400,
                detail="Filename must end with .pdf"
            )

        # Step 3: Check duplicate filename
        existing = db.query(Document).filter(
            Document.filename == new_filename,
            Document.id != document_id
        ).first()

        if existing:
            raise HTTPException(
                status_code=409,
                detail="Filename already exists"
            )

        # Step 4: Rename PDF file
        old_path = Path(document.file_path)
        new_path = old_path.with_name(new_filename)

        if old_path != new_path:

            if new_path.exists():
                raise HTTPException(
                    status_code=409,
                    detail="File already exists"
                )

            if old_path.exists():
                old_path.rename(new_path)

        # Step 5: Update ChromaDB metadata
        collection = get_collection()

        results = collection.get(
            where={"document_id": document_id},
            include=["metadatas"]
        )

        updated_metadatas = []

        for metadata in results["metadatas"]:
            metadata["source"] = new_filename
            updated_metadatas.append(metadata)

        if results["ids"]:
            collection.update(
                ids=results["ids"],
                metadatas=updated_metadatas
            )

        # Step 6: Update PostgreSQL
        document.filename = new_filename
        document.file_path = str(new_path)

        db.commit()

        # Step 7: Return response
        return {
            "message": "Document updated successfully",
            "document_id": document_id,
            "new_filename": new_filename
        }

    except HTTPException:
        raise

    except Exception as e:
        db.rollback()

        raise HTTPException(
            status_code=500,
            detail=str(e)
        )

    finally:
        db.close()