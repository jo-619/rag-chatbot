# Custom Chatbot Q&A (RAG Application)

Develop an AI system using LangChain and ChromaDB for document Q&A.

## 🎯 Project Goal

Build an AI chatbot that can answer user questions from custom documents (PDFs, text, or knowledge base), powered by LangChain and ChromaDB.

## 🏗️ Architecture Overview

### System Components

**Frontend (User Interface)**
- Simple web app using Streamlit

**Backend (Orchestration & Retrieval)**
- FastAPI or LangServe (serves the RAG pipeline)

### Core Components

#### 1. Document Loader & Preprocessing
- Upload PDF/Text/Docx files
- Split into chunks (RecursiveCharacterTextSplitter)
- Generate embeddings (OpenAIEmbeddings or OllamaEmbeddings for local models)

#### 2. Vector Store
- ChromaDB (local DB for fast semantic search)

#### 3. Retriever & LLM Chain
- Build a RetrievalQA chain with your chosen model
- Optionally use prompt templates for structured responses

#### 4. Response Generator
- Combine top-k relevant chunks
- Generate the answer
- Optionally highlight or cite the sources

#### 5. Chat Memory (Optional Phase 2)
- Use ConversationBufferMemory or ConversationSummaryMemory

## 🧩 Tech Stack

| Layer | Tool/Library | Notes |
|-------|--------------|-------|
| Frontend | Streamlit | Easy and fast for demo UI |
| Backend | FastAPI / LangServe | Handles LLM inference & retrieval |
| Vector Store | ChromaDB | Open-source, easy to integrate |
| Embeddings | OpenAI, Ollama, or HuggingFace | Choose based on online/offline mode |
| LLM | gpt-4, mistral, or llama3 | Configurable backend |
| File Handling | PyMuPDF, langchain.document_loaders | For PDFs, Docs |
| Optional | Docker | For deployment |

## 🗂️ Project Structure

```
rag-chatbot/
│
├── backend/
│   ├── app.py                # FastAPI entrypoint
│   ├── pipelines/
│   │   ├── rag_pipeline.py   # LangChain chain setup
│   │   └── utils.py
│   ├── data/
│   │   └── documents/        # Uploaded docs
│   └── chroma/               # ChromaDB persistence
│
├── frontend/
│   ├── streamlit_app.py
│   └── assets/
│
├── requirements.txt
└── README.md
```

## 🚀 Implementation Plan

### Phase 1 — Core Functionality (MVP)
- [ ] Set up document upload and embedding pipeline
- [ ] Store vectors in ChromaDB
- [ ] Query system with RetrievalQA chain
- [ ] Display answers on Streamlit UI

### Phase 2 — Polish
- [ ] Add source citations
- [ ] Enable multi-document support
- [ ] Add chat memory
- [ ] Improve UI with Markdown rendering & collapsible history

### Phase 3 — Advanced
- [ ] Add local LLM support (Ollama, Mistral)
- [ ] Integrate RAG evaluation metrics
- [ ] Deploy via Docker + Render / Railway / HuggingFace Spaces