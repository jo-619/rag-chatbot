#!/usr/bin/env python3
"""
Test script for RAG Chatbot functionality
"""

import os
import sys
from pathlib import Path

# Add backend to path
backend_dir = Path(__file__).parent / "backend"
sys.path.append(str(backend_dir))

from pipelines.rag_pipeline import RAGPipeline

def create_test_document():
    """Create a test document for testing"""
    test_content = """
    Artificial Intelligence (AI) is a branch of computer science that aims to create 
    intelligent machines that can perform tasks that typically require human intelligence. 
    These tasks include learning, reasoning, problem-solving, perception, and language understanding.
    
    Machine Learning is a subset of AI that focuses on the development of algorithms and 
    statistical models that enable computer systems to improve their performance on a specific 
    task through experience, without being explicitly programmed.
    
    Deep Learning is a subset of machine learning that uses artificial neural networks with 
    multiple layers to model and understand complex patterns in data. It has been particularly 
    successful in areas such as image recognition, natural language processing, and speech recognition.
    
    Natural Language Processing (NLP) is a field of AI that focuses on the interaction between 
    computers and humans through natural language. The ultimate objective of NLP is to read, 
    decipher, understand, and make sense of human language in a valuable way.
    """
    
    test_file_path = "backend/data/documents/test_ai_document.txt"
    Path(test_file_path).parent.mkdir(parents=True, exist_ok=True)
    
    with open(test_file_path, "w", encoding="utf-8") as f:
        f.write(test_content)
    
    return test_file_path

def test_rag_pipeline():
    """Test the RAG pipeline functionality"""
    print("🧪 Testing RAG Pipeline...")
    
    try:
        # Initialize pipeline
        print("1. Initializing pipeline...")
        pipeline = RAGPipeline()
        pipeline.initialize()
        print("✅ Pipeline initialized successfully")
        
        # Create test document
        print("2. Creating test document...")
        test_file = create_test_document()
        print(f"✅ Test document created: {test_file}")
        
        # Add document to pipeline
        print("3. Adding document to pipeline...")
        pipeline.add_documents([test_file])
        print("✅ Document added successfully")
        
        # Test queries
        test_questions = [
            "What is Artificial Intelligence?",
            "What is the difference between machine learning and deep learning?",
            "What is Natural Language Processing?",
            "How do neural networks work?"
        ]
        
        print("4. Testing Q&A functionality...")
        for i, question in enumerate(test_questions, 1):
            print(f"\n   Question {i}: {question}")
            result = pipeline.query(question)
            print(f"   Answer: {result['answer'][:100]}...")
            print(f"   Sources found: {len(result['source_documents'])}")
        
        print("\n✅ All tests completed successfully!")
        print("\n🚀 Your RAG chatbot is ready to use!")
        print("   Run: streamlit run frontend/streamlit_app.py")
        
    except Exception as e:
        print(f"❌ Test failed: {str(e)}")
        print("\n🔧 Troubleshooting:")
        print("1. Make sure you have set your OPENAI_API_KEY in .env file")
        print("2. Install all dependencies: pip install -r requirements.txt")
        print("3. Check that all directories exist")

if __name__ == "__main__":
    test_rag_pipeline()
