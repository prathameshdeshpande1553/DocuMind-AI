# 🤖 DocuMind AI – AI Document Intelligence & Enterprise Knowledge Assistant

<p align="center">
  <b>Transforming Enterprise Documents into Intelligent and Searchable Knowledge</b>
</p>

## 🌐 Live Project Links

- **Live Application:** https://documind-ai-b5xxaqxwexthj9az6eegu4.streamlit.app/
- **Backend API:** https://documind-ai-backend-8lst.onrender.com
- **Swagger API Documentation:** https://documind-ai-backend-8lst.onrender.com/docs
- **GitHub Repository:** https://github.com/prathameshdeshpande1553/DocuMind-AI

---

## 📌 Project Overview

DocuMind AI is an AI-powered Enterprise Knowledge Assistant designed to transform unstructured organizational documents into searchable knowledge.

It enables employees to upload PDF documents, ask questions in natural language and receive contextual, source-backed answers using **Retrieval-Augmented Generation (RAG)** and **Agentic AI**.

The platform combines FastAPI, LangGraph, Groq LLM, ChromaDB, PostgreSQL and Redis to provide intelligent document retrieval, answer generation, source attribution and response caching.

## 🎯 Project Objective

To develop a RAG-powered agentic knowledge assistant that can:

- 🧠 Understand employee questions.
- 🔍 Identify relevant enterprise information.
- 📄 Retrieve supporting document content.
- 💬 Generate accurate and context-aware responses.
- 📚 Provide references to source documents and page numbers.
- ⚡ Manage document knowledge efficiently.

## ✨ Key Features

- 📄 PDF document upload and processing.
- 📝 Automatic PDF text extraction.
- ✂️ Text chunking and embedding generation.
- 🔍 Semantic document search.
- 🧠 Retrieval-Augmented Generation (RAG).
- 🤖 LangGraph-based agent workflow.
- 🎯 LLM-based document relevance grading.
- 💬 Context-aware answer generation using Groq.
- 📚 Source attribution with document name and page number.
- ⚡ Redis-based response caching.
- 🗄️ PostgreSQL chat history management.
- 📝 Document rename and delete functionality.
- 🚀 FastAPI REST API endpoints.
- 🖥️ Streamlit web-based dashboard.

## 🛠️ Technology Stack

| Category | Technology |
|---|---|
| 💻 Programming Language | Python |
| 🚀 Backend Framework | FastAPI |
| 🔗 API Architecture | REST API |
| ⚙️ ASGI Server | Uvicorn |
| 🗄️ Relational Database | PostgreSQL |
| ⚡ Caching System | Redis / Memurai |
| 🧠 Large Language Model | Groq LLM API |
| 🤖 Agentic AI Framework | LangGraph |
| 📚 RAG Pipeline | Custom RAG Pipeline |
| 🧩 Text Processing | LangChain Text Splitters |
| 🔍 Vector Database | ChromaDB |
| 🧮 Embeddings | Sentence Transformers |
| 📄 PDF Processing | PyMuPDF |
| 🔧 ORM | SQLAlchemy |
| ✅ Data Validation | Pydantic |
| 🔐 Environment Configuration | Python-dotenv |
| 🖥️ Frontend Dashboard | Streamlit |
| 🧪 API Documentation & Testing | Swagger UI (OpenAPI) |
| 🌐 Version Control | Git & GitHub |
| ☁️ Backend Hosting | Render |
| 🖥️ Frontend Hosting | Streamlit Community Cloud |

## 🏗️ System Architecture

The application follows a document processing and retrieval-based question-answering workflow.

1. 📤 Users upload PDF documents through the Streamlit dashboard.
2. 🚀 FastAPI handles document upload requests.
3. 📄 PyMuPDF extracts text from uploaded PDFs.
4. ✂️ Extracted text is divided into smaller chunks.
5. 🧮 Sentence Transformers generate vector embeddings.
6. 🔍 ChromaDB stores document chunks and embeddings.
7. 💬 Users submit natural language questions through the AI Assistant.
8. ⚡ Redis checks whether an answer is already cached.
9. 🤖 On a cache miss, LangGraph executes the agent workflow.
10. 🔎 ChromaDB retrieves relevant document chunks.
11. 🎯 An LLM-based relevance grader evaluates retrieved content.
12. 🧠 Groq generates an answer using relevant document context.
13. 📚 The system returns the answer with source document and page references.
14. 🗄️ PostgreSQL stores the conversation history.

## 📂 Project Structure

```text
AI_Document_Intelligence/
│
├── backend/
│   ├── agent/
│   │   ├── __init__.py
│   │   └── graph.py
│   │
│   ├── rag/
│   │   ├── document_processor.py
│   │   ├── embeddings.py
│   │   ├── llm.py
│   │   ├── pdf_loader.py
│   │   ├── rag_pipeline.py
│   │   ├── text_splitter.py
│   │   └── vector_store.py
│   │
│   ├── routes/
│   │   ├── chat.py
│   │   ├── search.py
│   │   └── upload.py
│   │
│   ├── config.py
│   ├── main.py
│   └── redis_cache.py
│
├── database/
│   ├── connection.py
│   └── models.py
│
├── frontend/
│   ├── app.py
│   └── requirements.txt
│
├── create_tables.py
├── requirements.txt
├── .gitignore
└── README.md
```

## ⚙️ Installation and Setup

### 1️⃣ Clone the Repository

```bash
git clone https://github.com/prathameshdeshpande1553/DocuMind-AI.git
```

### 2️⃣ Navigate to the Project Directory

```bash
cd DocuMind-AI
```

### 3️⃣ Create a Virtual Environment

```bash
python -m venv venv
```

Activate the environment in Windows PowerShell:

```powershell
.\venv\Scripts\Activate.ps1
```

### 4️⃣ Install Dependencies

```bash
pip install -r requirements.txt
```

### 5️⃣ Configure Environment Variables

Create a `.env` file in the project root directory.

Add your own configuration:

```env
GROQ_API_KEY=your_groq_api_key
GROQ_MODEL=your_groq_model

DB_USER=your_database_username
DB_PASSWORD=your_database_password
DB_HOST=localhost
DB_PORT=5433
DB_NAME=documind_ai
```

⚠️ **Security Note:** Never commit `.env` files or expose API keys and database credentials on GitHub.

### 6️⃣ Start Required Services

Ensure the following services are running:

- 🗄️ PostgreSQL database.
- ⚡ Redis-compatible Memurai service.

### 7️⃣ Create Database Tables

```bash
python create_tables.py
```

### 8️⃣ Run FastAPI Backend

```bash
uvicorn backend.main:app --reload
```

Open the API documentation in your browser:

```text
http://127.0.0.1:8000/docs
```

### 9️⃣ Run Streamlit Dashboard

Open another terminal and execute:

```bash
pip install -r frontend/requirements.txt
```

Then run:

```bash
streamlit run frontend/app.py
```

The DocuMind AI dashboard will open in your browser.

## 🔗 API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| POST | `/upload` | Upload PDF documents |
| GET | `/documents` | List uploaded documents |
| POST | `/ask` | Ask questions about documents |
| GET | `/chat-history` | Retrieve chat history |
| POST | `/search` | Search document chunks |
| DELETE | `/documents/{document_id}` | Delete a document |
| PUT | `/documents/{document_id}` | Rename a document |
| GET | `/health` | Check API health |

## 🧪 Testing

The following workflows have been tested:

- 📄 PDF document retrieval.
- 💬 Relevant question answering.
- 🚫 Irrelevant question fallback.
- 📚 Source document and page attribution.
- ⚡ Redis cache MISS.
- 🚀 Redis cache HIT.
- 🗄️ PostgreSQL chat history integration.

API testing has been performed through FastAPI Swagger UI.

Further Postman validation is planned.

## 📊 Project Status

**Current Status: Successfully Deployed and Tested on Cloud ✅**

Completed functionality includes:

- PDF document processing.
- RAG-based question answering.
- LangGraph agent workflow.
- Groq LLM integration.
- ChromaDB vector storage.
- PostgreSQL database integration.
- Redis response caching.
- FastAPI backend.
- Streamlit dashboard.

### 🚧 Remaining Work

- Additional reliability and error-handling improvements.
- Postman API testing.
- LinkedIn project progress documentation.

## 🔮 Future Enhancements

- 📁 Support for additional document formats.
- 🤖 Advanced agentic workflows.
- 🎯 Improved retrieval accuracy.
- 🔐 Enterprise authentication and access control.
- ☁️ Improved deployment scalability.

## 👨‍💻 Developer

**Prathamesh Deshpande**  
Aspiring AI Engineer | Python | Machine Learning | Deep Learning | Generative AI

This project was developed as part of my journey toward becoming an AI Engineer, focusing on building practical AI-powered applications using modern AI technologies.

**GitHub:** [Prathamesh Deshpande](https://github.com/prathameshdeshpande1553)

**Project Repository:** [DocuMind AI](https://github.com/prathameshdeshpande1553/DocuMind-AI)

---

⭐ If you find this project interesting, consider giving it a star!