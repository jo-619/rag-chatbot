# 🤖 RAG Chatbot - Document Q&A System

A powerful **Retrieval-Augmented Generation (RAG)** chatbot built with **LangChain** and **ChromaDB** that lets you upload documents and ask questions about their content.

## ✨ Features

- 📄 **Multi-format Support**: Upload PDF, TXT, and DOCX files
- 🤖 **Dual AI Backend**: Choose between OpenAI or local Ollama models
- 💰 **Cost-Effective**: Use free local embeddings with Ollama
- 🔒 **Privacy-First**: Local processing keeps your documents private
- 💾 **Persistent Storage**: ChromaDB vector store with conversation memory
- 🎯 **Source Citations**: See which documents informed each answer
- 🚀 **Modern Stack**: Built with latest LangChain LCEL patterns

## 🏗️ Architecture

```
Document Upload → Text Splitting → Embeddings → Vector Store → Retrieval → LLM → Response
     ↓              ↓               ↓            ↓            ↓        ↓        ↓
   PDF/TXT/DOCX → Chunks → OpenAI/Ollama → ChromaDB → Similarity → GPT/Mistral → Answer + Sources
```

## 🚀 Quick Start

### Prerequisites

- Python 3.8+
- [Ollama](https://ollama.ai) (optional, for local models)

### Installation

1. **Clone the repository**
   ```bash
   git clone https://github.com/yourusername/rag-chatbot.git
   cd rag-chatbot
   ```

2. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

3. **Configure environment**
   ```bash
   cp .env.example .env
   # Edit .env with your preferences
   ```

4. **Run the application**
   ```bash
   python run_app.py
   ```

5. **Open your browser** to http://localhost:8501

## ⚙️ Configuration

### Environment Variables (.env)

```bash
# Embedding Configuration
EMBEDDING_TYPE=ollama                    # Choose: "openai" or "ollama"
OLLAMA_EMBEDDING_MODEL=nomic-embed-text  # Ollama embedding model
OLLAMA_LLM_MODEL=mistral                 # Ollama LLM model

# OpenAI Configuration (if using OpenAI)
OPENAI_API_KEY=your_api_key_here
OPENAI_MODEL=gpt-3.5-turbo

# Storage
CHROMA_PERSIST_DIRECTORY=backend/chroma
LOG_LEVEL=INFO
```

### Setup Options

#### Option 1: Local Models (Free) 🆓
```bash
# Install Ollama
curl -fsSL https://ollama.ai/install.sh | sh

# Pull required models
ollama pull nomic-embed-text  # For embeddings
ollama pull mistral           # For LLM

# Set environment
EMBEDDING_TYPE=ollama
```

#### Option 2: OpenAI Models 💳
```bash
# Get API key from https://platform.openai.com
EMBEDDING_TYPE=openai
OPENAI_API_KEY=your_key_here
```

## 📖 Usage

1. **Start the application** with `python run_app.py`
2. **Upload documents** using the sidebar file uploader
3. **Wait for processing** - documents are split and embedded
4. **Ask questions** in the chat interface
5. **View sources** - expand source citations to see relevant document sections

### Supported File Types

- **PDF** (.pdf) - Text extraction from PDF documents
- **Text** (.txt) - Plain text files
- **Word** (.docx, .doc) - Microsoft Word documents

### Example Questions

- "What is this document about?"
- "Summarize the main points"
- "What are the key features mentioned?"
- "How does [specific topic] work according to the document?"

## 🛠️ Development

### Project Structure

```
rag-chatbot/
├── backend/
│   ├── app.py                 # FastAPI backend (optional)
│   ├── pipelines/
│   │   ├── rag_pipeline.py    # Core RAG logic
│   │   └── utils.py           # Utility functions
│   ├── data/documents/        # Uploaded documents (temp)
│   └── chroma/               # ChromaDB vector store
├── frontend/
│   └── streamlit_app.py      # Streamlit web interface
├── requirements.txt          # Python dependencies
├── run_app.py               # Application launcher
├── .env.example             # Environment template
└── README.md                # This file
```

### Key Components

- **RAGPipeline** (`rag_pipeline.py`) - Core document processing and Q&A
- **Streamlit UI** (`streamlit_app.py`) - Web interface for uploads and chat
- **ChromaDB** - Vector database for semantic search
- **LangChain LCEL** - Modern chain composition for RAG workflow

## 🧪 Testing

```bash
# Test document loading
python -c "
from backend.pipelines.rag_pipeline import RAGPipeline
pipeline = RAGPipeline()
pipeline.initialize()
print('✅ Pipeline initialized successfully')
"

# Test with sample document
# Upload sample_doc.txt through the web interface
```

## 📊 Performance

### Local vs OpenAI Comparison

| Metric | Ollama (Local) | OpenAI |
|--------|---------------|---------|
| **Cost** | Free | ~$0.0001/1K tokens |
| **Privacy** | 100% Local | Data sent to OpenAI |
| **Speed** | Depends on hardware | Network dependent |
| **Quality** | Very Good | Excellent |
| **Offline** | ✅ Works | ❌ Requires internet |

## 🔧 Troubleshooting

### Common Issues

1. **"No module named 'pypdf'"**
   ```bash
   pip install pypdf
   ```

2. **"Ollama connection error"**
   ```bash
   # Make sure Ollama is running
   ollama serve
   ```

3. **"OpenAI API quota exceeded"**
   - Switch to local models: `EMBEDDING_TYPE=ollama`
   - Or add credits to your OpenAI account

4. **"Vector store initialization failed"**
   ```bash
   # Clear vector store and restart
   rm -rf backend/chroma
   ```

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🙏 Acknowledgments

- **[LangChain](https://langchain.com)** - RAG framework and integrations
- **[ChromaDB](https://www.trychroma.com)** - Vector database
- **[Streamlit](https://streamlit.io)** - Web interface framework
- **[Ollama](https://ollama.ai)** - Local LLM runtime
- **[OpenAI](https://openai.com)** - GPT models and embeddings

---

**Built with ❤️ using LangChain and ChromaDB**