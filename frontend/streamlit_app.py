"""
Streamlit Web Interface for RAG Chatbot

This module provides a user-friendly web interface for the RAG chatbot using Streamlit.
Users can upload documents, configure settings, and interact with the AI assistant
through a chat interface with source citations.

Features:
- Document upload interface (PDF, TXT, DOCX)
- Real-time chat with the RAG pipeline
- Source document citations
- Session state management
- Error handling and user feedback

Author: AI Assistant
Created: 2025
License: MIT
"""

import streamlit as st
import os
import sys
from pathlib import Path
from typing import List

# Add the backend directory to Python path
backend_dir = Path(__file__).parent.parent / "backend"
sys.path.append(str(backend_dir))

from pipelines.rag_pipeline import RAGPipeline
from pipelines.utils import save_uploaded_files, cleanup_temp_files, validate_file_type

# Page configuration
st.set_page_config(
    page_title="RAG Chatbot",
    page_icon="🤖",
    layout="wide"
)

# Initialize session state
if "pipeline" not in st.session_state:
    st.session_state.pipeline = None
if "messages" not in st.session_state:
    st.session_state.messages = []

def initialize_pipeline():
    """Initialize the RAG pipeline"""
    try:
        pipeline = RAGPipeline()
        pipeline.initialize()
        return pipeline
    except ValueError as e:
        if "OPENAI_API_KEY" in str(e):
            st.error("🔑 OpenAI API key is required!")
            st.info("Please create a .env file with your OpenAI API key. See .env.example for template.")
        else:
            st.error(f"Configuration error: {str(e)}")
        return None
    except Exception as e:
        st.error(f"Error initializing pipeline: {str(e)}")
        return None

def main():
    st.title("🤖 RAG Chatbot - Document Q&A")
    st.markdown("Upload documents and ask questions about their content!")
    
    # Initialize pipeline if not already done
    if st.session_state.pipeline is None:
        with st.spinner("Initializing RAG pipeline..."):
            st.session_state.pipeline = initialize_pipeline()
    
    if st.session_state.pipeline is None:
        st.error("Failed to initialize pipeline. Please check your OpenAI API key.")
        st.stop()
    
    # Sidebar for document upload
    with st.sidebar:
        st.header("📄 Document Upload")
        
        uploaded_files = st.file_uploader(
            "Choose files",
            type=["pdf", "txt", "docx", "doc"],
            accept_multiple_files=True,
            help="Upload PDF, TXT, or DOCX files"
        )
        
        if uploaded_files:
            # Validate file types
            invalid_files = [f.name for f in uploaded_files if not validate_file_type(f.name)]
            if invalid_files:
                st.error(f"Unsupported file types: {', '.join(invalid_files)}")
                st.info("Supported formats: PDF, TXT, DOCX, DOC")
            else:
                if st.button("📤 Upload Documents"):
                    with st.spinner("Processing documents..."):
                        try:
                            # Save uploaded files
                            saved_paths = save_uploaded_files(uploaded_files)
                            
                            # Add documents to pipeline
                            st.session_state.pipeline.add_documents(saved_paths)
                            
                            # Clean up temporary files
                            cleanup_temp_files(saved_paths)
                            
                            st.success(f"Successfully uploaded {len(uploaded_files)} document(s)!")
                            st.rerun()
                            
                        except Exception as e:
                            st.error(f"Error uploading documents: {str(e)}")
                            # Clean up files even if there was an error
                            cleanup_temp_files(saved_paths)
        
        st.markdown("---")
        st.markdown("### 📋 Instructions")
        st.markdown("""
        1. Upload your documents using the file uploader
        2. Wait for processing to complete
        3. Ask questions about your documents in the chat
        4. Get answers with source citations
        """)
    
    # Main chat interface
    st.header("💬 Chat with your documents")
    
    # Display chat messages
    for message in st.session_state.messages:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])
            
            # Show source documents if available
            if "sources" in message and message["sources"]:
                with st.expander("📚 Sources"):
                    for i, source in enumerate(message["sources"], 1):
                        st.markdown(f"**Source {i}:**")
                        st.text(source["content"][:200] + "..." if len(source["content"]) > 200 else source["content"])
                        if source["metadata"]:
                            st.caption(f"Metadata: {source['metadata']}")
    
    # Chat input
    if prompt := st.chat_input("Ask a question about your documents..."):
        # Add user message to chat history
        st.session_state.messages.append({"role": "user", "content": prompt})
        
        # Display user message
        with st.chat_message("user"):
            st.markdown(prompt)
        
        # Generate and display assistant response
        with st.chat_message("assistant"):
            with st.spinner("Thinking..."):
                try:
                    # Query the RAG pipeline
                    result = st.session_state.pipeline.query(prompt)
                    
                    # Display answer
                    st.markdown(result["answer"])
                    
                    # Add assistant message to chat history
                    st.session_state.messages.append({
                        "role": "assistant", 
                        "content": result["answer"],
                        "sources": result["source_documents"]
                    })
                    
                except Exception as e:
                    error_msg = f"Error processing query: {str(e)}"
                    st.error(error_msg)
                    st.session_state.messages.append({"role": "assistant", "content": error_msg})
    
    # Clear chat button
    if st.button("🗑️ Clear Chat"):
        st.session_state.messages = []
        st.rerun()

if __name__ == "__main__":
    main()
