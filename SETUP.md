# RAG Chatbot Setup Guide

## 🚀 Quick Start

### 1. Install Dependencies
```bash
pip install -r requirements.txt
```

### 2. Configure Environment
```bash
# Copy the example environment file
cp .env.example .env

# Edit .env file and add your OpenAI API key
OPENAI_API_KEY=your_actual_api_key_here
```

### 3. Run the Application
```bash
python run_app.py
```

The app will start at: http://localhost:8501

## 📖 Usage

1. **Upload Documents**: Use the sidebar to upload PDF, TXT, or DOCX files
2. **Ask Questions**: Type questions about your documents in the chat interface
3. **View Sources**: Expand the "Sources" section to see which documents informed the answer

## 🔧 Configuration

### Environment Variables (.env)
- `OPENAI_API_KEY`: Your OpenAI API key (required)
- `OPENAI_MODEL`: Model to use (default: gpt-3.5-turbo)
- `CHROMA_PERSIST_DIRECTORY`: Vector database location (default: backend/chroma)
- `LOG_LEVEL`: Logging level (default: INFO)

### Supported File Types
- PDF (.pdf)
- Text files (.txt)
- Word documents (.docx, .doc)

## 🛠️ Development

### Project Structure
```
├── backend/
│   ├── app.py              # FastAPI entry point
│   ├── pipelines/
│   │   ├── rag_pipeline.py # Core RAG logic
│   │   └── utils.py        # Utility functions
│   ├── data/documents/     # Uploaded documents
│   └── chroma/            # Vector database
├── frontend/
│   └── streamlit_app.py   # Streamlit UI
├── requirements.txt       # Dependencies
└── run_app.py            # Application launcher
```

### Testing
```bash
# Test basic functionality
python backend/app.py

# Test with sample documents
python test_rag.py
```

## 🐛 Troubleshooting

### Common Issues

1. **"OPENAI_API_KEY is required"**
   - Make sure you've created a `.env` file
   - Verify your API key is correct and has credits

2. **Import errors**
   - Run: `pip install -r requirements.txt --upgrade`
   - Ensure you're using Python 3.8+

3. **ChromaDB persistence issues**
   - Delete the `backend/chroma` directory and restart
   - Check file permissions

### Getting Help
- Check the logs in the terminal
- Ensure all dependencies are installed
- Verify your OpenAI API key is valid