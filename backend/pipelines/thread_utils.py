"""
Thread Management Utilities

Helper functions for managing thread-specific operations like cleanup,
document management, and thread statistics.

Author: AI Assistant
Created: 2025
License: MIT
"""

import os
import shutil
from pathlib import Path
from typing import List, Dict, Any
import logging

logger = logging.getLogger(__name__)

def cleanup_thread_documents(thread_id: str) -> bool:
    """
    Clean up all documents associated with a thread.
    
    Args:
        thread_id (str): Thread ID to clean up
        
    Returns:
        bool: True if cleanup successful, False otherwise
    """
    try:
        thread_doc_dir = Path(f"backend/data/documents/thread_{thread_id}")
        if thread_doc_dir.exists():
            shutil.rmtree(thread_doc_dir)
            logger.info(f"Cleaned up documents for thread {thread_id}")
        
        # Also clean up vector store
        vector_store_dir = Path(f"backend/chroma/thread_{thread_id}")
        if vector_store_dir.exists():
            shutil.rmtree(vector_store_dir)
            logger.info(f"Cleaned up vector store for thread {thread_id}")
        
        return True
    except Exception as e:
        logger.error(f"Error cleaning up thread {thread_id}: {e}")
        return False

def get_thread_document_stats(thread_id: str) -> Dict[str, Any]:
    """
    Get document statistics for a specific thread.
    
    Args:
        thread_id (str): Thread ID to analyze
        
    Returns:
        Dict: Document statistics
    """
    stats = {
        "document_count": 0,
        "total_size_bytes": 0,
        "file_types": {},
        "document_names": []
    }
    
    try:
        thread_doc_dir = Path(f"backend/data/documents/thread_{thread_id}")
        if not thread_doc_dir.exists():
            return stats
        
        for doc_file in thread_doc_dir.iterdir():
            if doc_file.is_file():
                stats["document_count"] += 1
                stats["total_size_bytes"] += doc_file.stat().st_size
                stats["document_names"].append(doc_file.name)
                
                # Track file types
                ext = doc_file.suffix.lower()
                stats["file_types"][ext] = stats["file_types"].get(ext, 0) + 1
        
    except Exception as e:
        logger.error(f"Error getting stats for thread {thread_id}: {e}")
    
    return stats

def migrate_old_documents_to_threads():
    """
    Migrate documents from old single-directory structure to thread-based structure.
    This is a one-time migration helper.
    """
    old_doc_dir = Path("backend/data/documents")
    if not old_doc_dir.exists():
        return
    
    # Look for files directly in the documents directory (not in thread subdirs)
    old_files = [f for f in old_doc_dir.iterdir() 
                 if f.is_file() and not f.name.startswith('.')]
    
    if old_files:
        logger.info(f"Found {len(old_files)} old documents to migrate")
        
        # Create a migration thread for old documents
        migration_dir = old_doc_dir / "thread_migration"
        migration_dir.mkdir(exist_ok=True)
        
        for old_file in old_files:
            try:
                new_path = migration_dir / old_file.name
                old_file.rename(new_path)
                logger.info(f"Migrated {old_file.name}")
            except Exception as e:
                logger.error(f"Error migrating {old_file.name}: {e}")

def create_thread_directories(thread_id: str):
    """
    Create necessary directories for a new thread.
    
    Args:
        thread_id (str): Thread ID to create directories for
    """
    # Document directory
    doc_dir = Path(f"backend/data/documents/thread_{thread_id}")
    doc_dir.mkdir(parents=True, exist_ok=True)
    
    # Vector store directory will be created by ChromaDB when needed
    logger.info(f"Created directories for thread {thread_id}")

def validate_thread_integrity(thread_id: str, document_paths: List[str]) -> List[str]:
    """
    Validate that all documents in a thread still exist and return valid paths.
    
    Args:
        thread_id (str): Thread ID to validate
        document_paths (List[str]): List of document paths to validate
        
    Returns:
        List[str]: List of valid document paths
    """
    valid_paths = []
    
    for doc_path in document_paths:
        doc_file = Path(doc_path)
        if doc_file.exists() and doc_file.is_file():
            valid_paths.append(doc_path)
        else:
            logger.warning(f"Document not found: {doc_path}")
    
    return valid_paths