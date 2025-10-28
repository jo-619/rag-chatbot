"""
Streamlit Web Interface for RAG Chatbot with Chat Threads

This module provides a user-friendly web interface for the RAG chatbot using Streamlit.
Features chat threads like ChatGPT, where each thread has its own documents and conversation history.

Features:
- Multiple chat threads with independent memory
- Thread-specific document upload and storage
- Real-time chat with the RAG pipeline
- Source document citations per thread
- Thread management (create, switch, rename, delete)
- Persistent thread storage

Author: AI Assistant
Created: 2025
License: MIT
"""

import streamlit as st
import os
import sys
from pathlib import Path
from typing import List, Optional
from datetime import datetime

# Add the backend directory to Python path
backend_dir = Path(__file__).parent.parent / "backend"
sys.path.append(str(backend_dir))

from pipelines.rag_pipeline import RAGPipeline
from pipelines.thread_manager import ThreadManager, ChatThread
from pipelines.utils import save_uploaded_files, cleanup_temp_files, validate_file_type

# Page configuration
st.set_page_config(
    page_title="RAG Chatbot - Threaded Conversations",
    page_icon="🧵",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for better UI
st.markdown("""
<style>
.thread-item {
    padding: 10px;
    margin: 5px 0;
    border-radius: 5px;
    cursor: pointer;
    border: 1px solid #ddd;
}
.thread-item:hover {
    background-color: #f0f0f0;
}
.thread-item.active {
    background-color: #e6f3ff;
    border-color: #007acc;
}
.thread-title {
    font-weight: bold;
    margin-bottom: 5px;
}
.thread-info {
    font-size: 0.8em;
    color: #666;
}
.new-thread-btn {
    width: 100%;
    margin-bottom: 20px;
}
</style>
""", unsafe_allow_html=True)

# Initialize session state
def init_session_state():
    """Initialize Streamlit session state variables."""
    if "thread_manager" not in st.session_state:
        st.session_state.thread_manager = ThreadManager()
    
    if "current_pipeline" not in st.session_state:
        st.session_state.current_pipeline = None
    
    if "show_thread_settings" not in st.session_state:
        st.session_state.show_thread_settings = False

def get_or_create_pipeline(thread_id: str) -> RAGPipeline:
    """Get or create a RAG pipeline for the specified thread."""
    if (st.session_state.current_pipeline is None or 
        getattr(st.session_state.current_pipeline, 'thread_id', None) != thread_id):
        
        try:
            st.session_state.current_pipeline = RAGPipeline(thread_id=thread_id)
            st.session_state.current_pipeline.initialize()
        except Exception as e:
            st.error(f"Error initializing pipeline: {str(e)}")
            return None
    
    return st.session_state.current_pipeline

def create_new_thread():
    """Create a new chat thread."""
    title = f"New Chat {datetime.now().strftime('%m/%d %H:%M')}"
    thread = st.session_state.thread_manager.create_thread(title)
    st.session_state.current_pipeline = None  # Reset pipeline for new thread
    # Clear any file uploader cache for clean thread creation
    for key in list(st.session_state.keys()):
        if key.startswith("file_uploader_"):
            del st.session_state[key]
    st.rerun()

def switch_to_thread(thread_id: str):
    """Switch to a different thread."""
    if st.session_state.thread_manager.switch_thread(thread_id):
        st.session_state.current_pipeline = None  # Reset pipeline for thread switch
        # Clear any file uploader cache for clean thread switching
        for key in list(st.session_state.keys()):
            if key.startswith("file_uploader_"):
                del st.session_state[key]
        st.rerun()

def delete_thread(thread_id: str):
    """Delete a thread."""
    if st.session_state.thread_manager.delete_thread(thread_id):
        st.session_state.current_pipeline = None
        st.rerun()

def render_thread_sidebar():
    """Render the thread management sidebar."""
    with st.sidebar:
        st.title("🧵 Chat Threads")
        
        # New thread button
        if st.button("➕ New Thread", use_container_width=True, type="primary"):
            create_new_thread()
        
        st.divider()
        
        # Thread list
        threads = st.session_state.thread_manager.list_threads()
        current_thread_id = st.session_state.thread_manager.current_thread_id
        
        if not threads:
            st.info("No threads yet. Create your first thread!")
            return
        
        st.subheader("Your Conversations")
        
        for thread_info in threads:
            thread_id = thread_info["thread_id"]
            is_current = thread_info["is_current"]
            
            # Thread container
            with st.container():
                col1, col2 = st.columns([4, 1])
                
                with col1:
                    # Thread button
                    button_type = "primary" if is_current else "secondary"
                    if st.button(
                        f"{thread_info['title'][:30]}{'...' if len(thread_info['title']) > 30 else ''}",
                        key=f"thread_{thread_id}",
                        help=f"Docs: {thread_info['document_count']}, Messages: {thread_info['message_count']}",
                        use_container_width=True,
                        type=button_type
                    ):
                        if not is_current:
                            switch_to_thread(thread_id)
                
                with col2:
                    # Thread options
                    if st.button("⋮", key=f"options_{thread_id}", help="Thread options"):
                        st.session_state[f"show_options_{thread_id}"] = not st.session_state.get(f"show_options_{thread_id}", False)
                
                # Thread options (when expanded)
                if st.session_state.get(f"show_options_{thread_id}", False):
                    with st.expander("Thread Options", expanded=True):
                        # Rename thread
                        new_title = st.text_input(
                            "Rename thread:",
                            value=thread_info['title'],
                            key=f"rename_{thread_id}"
                        )
                        if st.button("Rename", key=f"rename_btn_{thread_id}"):
                            st.session_state.thread_manager.update_thread_title(thread_id, new_title)
                            st.session_state[f"show_options_{thread_id}"] = False
                            st.rerun()
                        
                        # Delete thread
                        if st.button(
                            "🗑️ Delete Thread",
                            key=f"delete_{thread_id}",
                            type="secondary",
                            help="This action cannot be undone"
                        ):
                            delete_thread(thread_id)
                
                # Thread stats
                st.caption(f"📄 {thread_info['document_count']} docs • 💬 {thread_info['message_count']} messages")
                
                if not is_current:
                    st.divider()

def render_document_upload(current_thread: ChatThread, pipeline: RAGPipeline):
    """Render the document upload interface for the current thread."""
    st.header("📄 Document Upload")
    
    # Show current documents
    existing_docs = []
    if current_thread.document_paths:
        # Filter out documents that no longer exist
        for doc_path in current_thread.document_paths:
            if Path(doc_path).exists():
                existing_docs.append(doc_path)
        
        # Update thread with only existing documents
        if len(existing_docs) != len(current_thread.document_paths):
            current_thread.document_paths = existing_docs
            st.session_state.thread_manager.save_thread(current_thread)
    
    if existing_docs:
        st.subheader("Documents in this thread:")
        for i, doc_path in enumerate(existing_docs):
            doc_name = Path(doc_path).name
            file_size = Path(doc_path).stat().st_size if Path(doc_path).exists() else 0
            st.write(f"📄 {doc_name} ({file_size // 1024}KB)")
    else:
        st.info("No documents uploaded to this thread yet.")
    
    # File uploader with thread-specific key to clear cache
    uploaded_files = st.file_uploader(
        "Add documents to this thread",
        type=["pdf", "txt", "docx", "doc"],
        accept_multiple_files=True,
        help="Upload PDF, TXT, or DOCX files",
        key=f"file_uploader_{current_thread.thread_id}"  # Thread-specific key
    )
    
    if uploaded_files:
        # Validate file types
        invalid_files = [f.name for f in uploaded_files if not validate_file_type(f.name)]
        if invalid_files:
            st.error(f"Unsupported file types: {', '.join(invalid_files)}")
            st.info("Supported formats: PDF, TXT, DOCX, DOC")
        else:
            if st.button("📤 Upload Documents", type="primary"):
                with st.spinner("Processing documents..."):
                    try:
                        # Save uploaded files to thread-specific directory
                        thread_doc_dir = f"backend/data/documents/thread_{current_thread.thread_id}"
                        saved_paths = save_uploaded_files(uploaded_files, thread_doc_dir)
                        
                        # Add documents to pipeline
                        pipeline.add_documents(saved_paths)
                        
                        # Add to thread with permanent paths
                        current_thread.add_documents(saved_paths)
                        st.session_state.thread_manager.save_thread(current_thread)
                        
                        # Files are saved permanently for the thread
                        
                        st.success(f"Successfully uploaded {len(uploaded_files)} document(s)!")
                        st.rerun()
                        
                    except Exception as e:
                        st.error(f"Error uploading documents: {str(e)}")
                        # Clean up files only if there was an error
                        try:
                            cleanup_temp_files(saved_paths)
                        except:
                            pass

def render_chat_interface(current_thread: ChatThread, pipeline: RAGPipeline):
    """Render the chat interface for the current thread."""
    st.header(f"💬 {current_thread.title}")
    
    # Create a container for messages that can scroll
    message_container = st.container()
    
    with message_container:
        # Display conversation history
        for message in current_thread.conversation_history:
            with st.chat_message(message["role"]):
                st.markdown(message["content"])
                
                # Show source documents if available
                if message.get("sources"):
                    with st.expander("📚 Sources"):
                        for i, source in enumerate(message["sources"], 1):
                            st.markdown(f"**Source {i}:**")
                            content_preview = source["content"][:200] + "..." if len(source["content"]) > 200 else source["content"]
                            st.text(content_preview)
                            if source.get("metadata"):
                                st.caption(f"Metadata: {source['metadata']}")
    
    # Chat input at the bottom
    if prompt := st.chat_input("Ask a question about your documents..."):
        # Add user message to thread
        current_thread.add_message("user", prompt)
        st.session_state.thread_manager.save_thread(current_thread)
        
        # Process the query and add response
        with st.spinner("Thinking..."):
            try:
                # Query the RAG pipeline
                result = pipeline.query(prompt)
                
                # Add assistant message to thread
                current_thread.add_message(
                    "assistant", 
                    result["answer"],
                    result["source_documents"]
                )
                st.session_state.thread_manager.save_thread(current_thread)
                
            except Exception as e:
                error_msg = f"Error processing query: {str(e)}"
                current_thread.add_message("assistant", error_msg)
                st.session_state.thread_manager.save_thread(current_thread)
        
        # Rerun to show the new message and response
        st.rerun()

def main():
    """Main application function."""
    init_session_state()
    
    # Render sidebar with threads
    render_thread_sidebar()
    
    # Get current thread
    current_thread = st.session_state.thread_manager.get_current_thread()
    
    if not current_thread:
        # No threads exist, create first one
        st.title("🤖 RAG Chatbot - Threaded Conversations")
        st.info("Welcome! Create your first chat thread to get started.")
        if st.button("Create First Thread", type="primary"):
            create_new_thread()
        return
    
    # Initialize pipeline for current thread
    pipeline = get_or_create_pipeline(current_thread.thread_id)
    if not pipeline:
        st.error("Failed to initialize pipeline. Please check your configuration.")
        return
    
    # Main content area
    tab1, tab2 = st.tabs(["💬 Chat", "📄 Documents"])
    
    with tab1:
        render_chat_interface(current_thread, pipeline)
    
    with tab2:
        render_document_upload(current_thread, pipeline)
    
    # Thread stats in sidebar
    with st.sidebar:
        st.divider()
        stats = st.session_state.thread_manager.get_thread_stats()
        st.metric("Total Threads", stats["total_threads"])
        st.metric("Total Messages", stats["total_messages"])
        st.metric("Total Documents", stats["total_documents"])

if __name__ == "__main__":
    main()