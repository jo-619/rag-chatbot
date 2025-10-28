"""
Thread Management Module

Handles chat thread creation, storage, and management for the RAG chatbot.
Each thread maintains its own document collection, vector store, and conversation history.

Features:
- Thread isolation (documents and chat history)
- Persistent thread storage
- Thread metadata management
- Conversation memory per thread

Author: AI Assistant
Created: 2025
License: MIT
"""

import os
import json
import uuid
from datetime import datetime
from typing import Dict, List, Optional, Any
from pathlib import Path
import logging

logger = logging.getLogger(__name__)

class ChatThread:
    """
    Represents a single chat thread with its own documents and conversation history.
    
    Attributes:
        thread_id (str): Unique identifier for the thread
        title (str): Human-readable thread title
        created_at (datetime): Thread creation timestamp
        updated_at (datetime): Last update timestamp
        document_paths (List[str]): Paths to documents in this thread
        conversation_history (List[Dict]): Chat messages and responses
        metadata (Dict): Additional thread metadata
    """
    
    def __init__(self, thread_id: str = None, title: str = "New Conversation"):
        """
        Initialize a new chat thread.
        
        Args:
            thread_id (str, optional): Unique thread ID. Generates new if None.
            title (str): Human-readable thread title.
        """
        self.thread_id = thread_id or str(uuid.uuid4())
        self.title = title
        self.created_at = datetime.now()
        self.updated_at = datetime.now()
        self.document_paths = []
        self.conversation_history = []
        self.metadata = {}
    
    def add_message(self, role: str, content: str, sources: List[Dict] = None):
        """
        Add a message to the conversation history.
        
        Args:
            role (str): Message role ('user' or 'assistant')
            content (str): Message content
            sources (List[Dict], optional): Source documents for assistant responses
        """
        message = {
            "role": role,
            "content": content,
            "timestamp": datetime.now().isoformat(),
            "sources": sources or []
        }
        self.conversation_history.append(message)
        self.updated_at = datetime.now()
    
    def add_documents(self, document_paths: List[str]):
        """
        Add documents to this thread.
        
        Args:
            document_paths (List[str]): Paths to document files
        """
        for path in document_paths:
            if path not in self.document_paths:
                self.document_paths.append(path)
        self.updated_at = datetime.now()
    
    def get_vector_store_path(self) -> str:
        """Get the ChromaDB path for this thread."""
        return f"backend/chroma/thread_{self.thread_id}"
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert thread to dictionary for JSON serialization."""
        return {
            "thread_id": self.thread_id,
            "title": self.title,
            "created_at": self.created_at.isoformat(),
            "updated_at": self.updated_at.isoformat(),
            "document_paths": self.document_paths,
            "conversation_history": self.conversation_history,
            "metadata": self.metadata
        }
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'ChatThread':
        """Create thread from dictionary."""
        thread = cls(
            thread_id=data["thread_id"],
            title=data["title"]
        )
        thread.created_at = datetime.fromisoformat(data["created_at"])
        thread.updated_at = datetime.fromisoformat(data["updated_at"])
        thread.document_paths = data.get("document_paths", [])
        thread.conversation_history = data.get("conversation_history", [])
        thread.metadata = data.get("metadata", {})
        return thread


class ThreadManager:
    """
    Manages multiple chat threads with persistent storage.
    
    Handles thread creation, deletion, switching, and persistence to disk.
    """
    
    def __init__(self, storage_path: str = "backend/threads"):
        """
        Initialize the thread manager.
        
        Args:
            storage_path (str): Directory path for thread storage
        """
        self.storage_path = Path(storage_path)
        self.storage_path.mkdir(parents=True, exist_ok=True)
        self.threads: Dict[str, ChatThread] = {}
        self.current_thread_id: Optional[str] = None
        self.load_threads()
    
    def create_thread(self, title: str = None) -> ChatThread:
        """
        Create a new chat thread.
        
        Args:
            title (str, optional): Thread title. Auto-generates if None.
        
        Returns:
            ChatThread: The newly created thread
        """
        if not title:
            # Auto-generate title based on timestamp
            title = f"Chat {datetime.now().strftime('%Y-%m-%d %H:%M')}"
        
        thread = ChatThread(title=title)
        self.threads[thread.thread_id] = thread
        self.current_thread_id = thread.thread_id
        self.save_thread(thread)
        
        logger.info(f"Created new thread: {thread.thread_id} - {title}")
        return thread
    
    def get_thread(self, thread_id: str) -> Optional[ChatThread]:
        """Get a thread by ID."""
        return self.threads.get(thread_id)
    
    def get_current_thread(self) -> Optional[ChatThread]:
        """Get the currently active thread."""
        if self.current_thread_id:
            return self.threads.get(self.current_thread_id)
        return None
    
    def switch_thread(self, thread_id: str) -> bool:
        """
        Switch to a different thread.
        
        Args:
            thread_id (str): ID of thread to switch to
        
        Returns:
            bool: True if switch successful, False if thread not found
        """
        if thread_id in self.threads:
            self.current_thread_id = thread_id
            logger.info(f"Switched to thread: {thread_id}")
            return True
        return False
    
    def delete_thread(self, thread_id: str) -> bool:
        """
        Delete a thread and its associated data.
        
        Args:
            thread_id (str): ID of thread to delete
        
        Returns:
            bool: True if deletion successful, False if thread not found
        """
        if thread_id not in self.threads:
            return False
        
        # Remove thread file
        thread_file = self.storage_path / f"{thread_id}.json"
        if thread_file.exists():
            thread_file.unlink()
        
        # Remove from memory
        del self.threads[thread_id]
        
        # Switch to another thread if current was deleted
        if self.current_thread_id == thread_id:
            if self.threads:
                self.current_thread_id = next(iter(self.threads.keys()))
            else:
                self.current_thread_id = None
        
        logger.info(f"Deleted thread: {thread_id}")
        return True
    
    def list_threads(self) -> List[Dict[str, Any]]:
        """
        Get list of all threads with summary information.
        
        Returns:
            List[Dict]: Thread summaries sorted by last update
        """
        summaries = []
        for thread in self.threads.values():
            summaries.append({
                "thread_id": thread.thread_id,
                "title": thread.title,
                "created_at": thread.created_at,
                "updated_at": thread.updated_at,
                "document_count": len(thread.document_paths),
                "message_count": len(thread.conversation_history),
                "is_current": thread.thread_id == self.current_thread_id
            })
        
        # Sort by last update (most recent first)
        summaries.sort(key=lambda x: x["updated_at"], reverse=True)
        return summaries
    
    def update_thread_title(self, thread_id: str, new_title: str) -> bool:
        """Update a thread's title."""
        if thread_id in self.threads:
            self.threads[thread_id].title = new_title
            self.threads[thread_id].updated_at = datetime.now()
            self.save_thread(self.threads[thread_id])
            return True
        return False
    
    def save_thread(self, thread: ChatThread):
        """Save a thread to disk."""
        thread_file = self.storage_path / f"{thread.thread_id}.json"
        with open(thread_file, 'w') as f:
            json.dump(thread.to_dict(), f, indent=2)
    
    def load_threads(self):
        """Load all threads from disk."""
        if not self.storage_path.exists():
            return
        
        for thread_file in self.storage_path.glob("*.json"):
            try:
                with open(thread_file, 'r') as f:
                    data = json.load(f)
                thread = ChatThread.from_dict(data)
                self.threads[thread.thread_id] = thread
                
                # Set first thread as current if none set
                if self.current_thread_id is None:
                    self.current_thread_id = thread.thread_id
                    
            except Exception as e:
                logger.error(f"Error loading thread {thread_file}: {e}")
        
        logger.info(f"Loaded {len(self.threads)} threads")
    
    def get_thread_stats(self) -> Dict[str, Any]:
        """Get overall statistics about threads."""
        if not self.threads:
            return {
                "total_threads": 0,
                "total_messages": 0,
                "total_documents": 0
            }
        
        total_messages = sum(len(t.conversation_history) for t in self.threads.values())
        total_documents = sum(len(t.document_paths) for t in self.threads.values())
        
        return {
            "total_threads": len(self.threads),
            "total_messages": total_messages,
            "total_documents": total_documents,
            "current_thread": self.current_thread_id
        }