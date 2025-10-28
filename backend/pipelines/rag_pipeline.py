"""
RAG Pipeline Module

This module implements a comprehensive Retrieval-Augmented Generation (RAG) pipeline
using LangChain and ChromaDB. It provides document loading, text splitting, embedding
generation, vector storage, and question-answering capabilities.

Key Features:
- Multi-format document support (PDF, TXT, DOCX)
- Dual embedding backends (OpenAI and Ollama)
- Persistent vector storage with ChromaDB
- Modern LangChain LCEL retrieval chains
- Source document citations in responses

Author: AI Assistant
Created: 2025
License: MIT
"""

import os
import logging
from typing import List, Optional
from pathlib import Path

import chromadb
from chromadb.config import Settings
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_community.document_loaders import PyPDFLoader, TextLoader, Docx2txtLoader
from langchain_openai import OpenAIEmbeddings, ChatOpenAI
from langchain_ollama import OllamaEmbeddings, ChatOllama
from langchain_community.vectorstores import Chroma
from langchain_core.output_parsers import StrOutputParser
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.runnables import RunnablePassthrough
from langchain_core.documents import Document
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class RAGPipeline:
    """
    Retrieval-Augmented Generation (RAG) Pipeline
    
    A comprehensive pipeline for document processing, embedding generation,
    vector storage, and question-answering using LangChain and ChromaDB.
    
    Features:
    - Support for multiple document formats (PDF, TXT, DOCX)
    - Configurable embedding backends (OpenAI, Ollama)
    - Persistent vector storage with ChromaDB
    - Modern LCEL-based retrieval chains
    - Source document citations
    
    Attributes:
        persist_directory (str): Directory for ChromaDB persistence
        embeddings: Configured embedding model (OpenAI or Ollama)
        text_splitter: Document chunking configuration
        vectorstore: ChromaDB vector store instance
        qa_chain: LangChain LCEL retrieval chain
        retriever: Document retriever interface
        llm: Language model for question answering
    """
    
    def __init__(self, persist_directory: str = "backend/chroma", thread_id: str = None):
        """
        Initialize the RAG pipeline with configurable backends.
        
        Args:
            persist_directory (str): Directory path for ChromaDB persistence.
                                   Defaults to "backend/chroma".
            thread_id (str, optional): Thread ID for thread-specific storage.
        
        Raises:
            ValueError: If embedding type is unsupported or required API keys are missing.
        """
        # Use thread-specific directory if thread_id provided
        if thread_id:
            self.persist_directory = f"{persist_directory}/thread_{thread_id}"
        else:
            self.persist_directory = persist_directory
        
        self.thread_id = thread_id
        
        # Configure embeddings based on environment variable
        embedding_type = os.getenv("EMBEDDING_TYPE", "ollama").lower()
        
        if embedding_type == "openai":
            if not os.getenv("OPENAI_API_KEY"):
                raise ValueError("OPENAI_API_KEY environment variable is required for OpenAI embeddings")
            self.embeddings = OpenAIEmbeddings()
            logger.info("Using OpenAI embeddings")
        elif embedding_type == "ollama":
            ollama_model = os.getenv("OLLAMA_EMBEDDING_MODEL", "nomic-embed-text")
            self.embeddings = OllamaEmbeddings(model=ollama_model)
            logger.info(f"Using Ollama embeddings with model: {ollama_model}")
        else:
            raise ValueError(f"Unsupported embedding type: {embedding_type}. Use 'openai' or 'ollama'")
        
        self.text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=1000,
            chunk_overlap=200,
            length_function=len,
        )
        
        # Initialize ChromaDB
        self.vectorstore = None
        self.qa_chain = None
        self.retriever = None
        self.llm = None
        
    def load_documents(self, file_paths: List[str]) -> List[Document]:
        """
        Load and parse documents from multiple file formats.
        
        Supports PDF, TXT, and DOCX files. Automatically filters out
        empty documents and provides detailed logging.
        
        Args:
            file_paths (List[str]): List of file paths to process.
        
        Returns:
            List[Document]: List of loaded LangChain Document objects
                          with content and metadata.
        
        Raises:
            Exception: Logs errors for individual files but continues processing.
        """
        documents = []
        
        logger.info(f"Loading {len(file_paths)} files")
        
        for file_path in file_paths:
            file_path = Path(file_path)
            
            # Check if file exists and is not empty
            if not file_path.exists():
                logger.error(f"File does not exist: {file_path}")
                continue
                
            if file_path.stat().st_size == 0:
                logger.warning(f"File is empty: {file_path}")
                continue
            
            try:
                # Choose appropriate loader based on file extension
                if file_path.suffix.lower() == '.pdf':
                    loader = PyPDFLoader(str(file_path))
                elif file_path.suffix.lower() == '.txt':
                    loader = TextLoader(str(file_path))
                elif file_path.suffix.lower() in ['.docx', '.doc']:
                    loader = Docx2txtLoader(str(file_path))
                else:
                    logger.warning(f"Unsupported file format: {file_path.suffix}")
                    continue
                
                docs = loader.load()
                
                # Filter out empty documents
                valid_docs = [doc for doc in docs if doc.page_content and doc.page_content.strip()]
                documents.extend(valid_docs)
                logger.info(f"Loaded {len(valid_docs)} documents from {file_path.name}")
                
            except Exception as e:
                logger.error(f"Error loading {file_path.name}: {str(e)}")
                
        logger.info(f"Successfully loaded {len(documents)} documents total")
        return documents
    
    def process_documents(self, documents: List[Document]) -> List[Document]:
        """Split documents into chunks"""
        if not documents:
            logger.warning("No documents to process")
            return []
        
        chunks = self.text_splitter.split_documents(documents)
        
        # Filter out empty chunks
        valid_chunks = []
        for chunk in chunks:
            if chunk.page_content and chunk.page_content.strip():
                valid_chunks.append(chunk)
            else:
                logger.warning("Skipping empty chunk")
        
        logger.info(f"Split documents into {len(valid_chunks)} valid chunks")
        return valid_chunks
    
    def create_vectorstore(self, documents: List[Document], collection_name: str = "documents"):
        """Create or update ChromaDB vector store"""
        if not documents:
            raise ValueError("Cannot create vector store with empty document list")
        
        try:
            # Create vector store
            self.vectorstore = Chroma.from_documents(
                documents=documents,
                embedding=self.embeddings,
                persist_directory=self.persist_directory,
                collection_name=collection_name
            )
            
            # Persist the vector store
            self.vectorstore.persist()
            logger.info(f"Created vector store with {len(documents)} documents")
            
        except Exception as e:
            logger.error(f"Error creating vector store: {str(e)}")
            raise
    
    def load_existing_vectorstore(self, collection_name: str = "documents"):
        """Load existing vector store from disk"""
        try:
            self.vectorstore = Chroma(
                persist_directory=self.persist_directory,
                embedding_function=self.embeddings,
                collection_name=collection_name
            )
            logger.info("Loaded existing vector store")
            return True
        except Exception as e:
            logger.warning(f"Could not load existing vector store: {str(e)}")
            return False
    
    def setup_qa_chain(self):
        """Setup the Q&A chain using modern LCEL pattern"""
        if not self.vectorstore:
            raise ValueError("Vector store not initialized")
        
        try:
            # Check if vector store has any documents
            try:
                collection = self.vectorstore._collection
                if collection.count() == 0:
                    logger.info("Vector store is empty - ready to add documents")
            except Exception:
                logger.info("Vector store initialized - ready to add documents")
        
            # Create retriever
            self.retriever = self.vectorstore.as_retriever(
                search_type="similarity",
                search_kwargs={"k": 4}
            )
            
            # Create prompt template
            prompt = ChatPromptTemplate.from_messages([
                ("system", "You are a helpful assistant. Use the following context to answer the question. If you cannot answer the question based on the context, say so."),
                ("human", "Context: {context}\n\nQuestion: {question}")
            ])
            
            # Create LLM - use same type as embeddings for consistency
            embedding_type = os.getenv("EMBEDDING_TYPE", "ollama").lower()
            
            if embedding_type == "openai":
                self.llm = ChatOpenAI(temperature=0, model="gpt-3.5-turbo")
            else:
                # Use Ollama LLM with one of the available models
                ollama_llm_model = os.getenv("OLLAMA_LLM_MODEL", "mistral")
                self.llm = ChatOllama(model=ollama_llm_model, temperature=0)
            
            # Create the chain using LCEL
            def format_docs(docs):
                return "\n\n".join([doc.page_content for doc in docs])
            
            self.qa_chain = (
                {"context": self.retriever | format_docs, "question": RunnablePassthrough()}
                | prompt
                | self.llm
                | StrOutputParser()
            )
            
            logger.info("Q&A chain setup complete")
            
        except Exception as e:
            logger.error(f"Error setting up Q&A chain: {str(e)}")
            # Still set up basic components even if there's an error
            self.llm = ChatOpenAI(temperature=0, model="gpt-3.5-turbo")
            raise
    
    def add_documents(self, file_paths: List[str]):
        """Add new documents to the existing vector store"""
        # Load and process documents
        documents = self.load_documents(file_paths)
        
        if not documents:
            raise ValueError("No valid documents could be loaded from the provided files. Please check that the files contain text content.")
        
        chunks = self.process_documents(documents)
        
        if not chunks:
            raise ValueError("No valid text chunks could be extracted from the documents. Please check that the files contain readable text.")
        
        if self.vectorstore:
            # Add to existing vector store
            self.vectorstore.add_documents(chunks)
            self.vectorstore.persist()
            logger.info(f"Added {len(chunks)} chunks to existing vector store")
        else:
            # Create new vector store
            self.create_vectorstore(chunks)
        
        # Recreate Q&A chain with updated vector store
        self.setup_qa_chain()
    
    def query(self, question: str) -> dict:
        """Query the RAG system"""
        if not self.qa_chain or not self.retriever:
            return {
                "answer": "Please upload some documents first before asking questions.",
                "source_documents": []
            }
        
        try:
            # Check if vector store has documents
            if hasattr(self.vectorstore, '_collection') and self.vectorstore._collection.count() == 0:
                return {
                    "answer": "No documents have been uploaded yet. Please upload some documents first.",
                    "source_documents": []
                }
            
            # Get source documents first
            source_docs = self.retriever.invoke(question)
            
            if not source_docs:
                return {
                    "answer": "No relevant documents found for your question. Please try rephrasing or upload more relevant documents.",
                    "source_documents": []
                }
            
            # Get the answer from the chain
            answer = self.qa_chain.invoke(question)
            
            return {
                "answer": answer,
                "source_documents": [
                    {
                        "content": doc.page_content,
                        "metadata": doc.metadata
                    }
                    for doc in source_docs
                ]
            }
        except Exception as e:
            logger.error(f"Error querying: {str(e)}")
            return {"answer": f"Error processing your question: {str(e)}", "source_documents": []}
    
    def initialize(self):
        """Initialize the pipeline - load existing vector store or create new one"""
        try:
            if not self.load_existing_vectorstore():
                logger.info("No existing vector store found. Ready to add documents.")
            else:
                # Only set up Q&A chain if vector store has documents
                try:
                    if hasattr(self.vectorstore, '_collection') and self.vectorstore._collection.count() > 0:
                        self.setup_qa_chain()
                        logger.info("Pipeline initialized with existing vector store")
                    else:
                        logger.info("Vector store exists but is empty. Ready to add documents.")
                except Exception as e:
                    logger.warning(f"Could not check vector store contents: {str(e)}. Ready to add documents.")
        except Exception as e:
            logger.error(f"Error during initialization: {str(e)}")
            # Continue anyway - user can still add documents
            logger.info("Pipeline initialized in fallback mode. Ready to add documents.")
