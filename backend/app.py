import os
import sys
from pathlib import Path

# Add the backend directory to Python path
backend_dir = Path(__file__).parent
sys.path.append(str(backend_dir))

from pipelines.rag_pipeline import RAGPipeline
from pipelines.utils import save_uploaded_files, cleanup_temp_files, validate_file_type

def main():
    """Main function for testing the RAG pipeline"""
    # Initialize pipeline
    pipeline = RAGPipeline()
    pipeline.initialize()
    
    print("RAG Pipeline initialized successfully!")
    print("Ready to process documents and answer questions.")

if __name__ == "__main__":
    main()
