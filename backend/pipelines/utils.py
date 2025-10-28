import os
import tempfile
from typing import List
from pathlib import Path

def save_uploaded_files(uploaded_files, upload_dir: str = "backend/data/documents") -> List[str]:
    """Save uploaded files to the specified directory and return file paths"""
    saved_paths = []
    
    # Create upload directory if it doesn't exist
    Path(upload_dir).mkdir(parents=True, exist_ok=True)
    
    for uploaded_file in uploaded_files:
        # Create a temporary file to save the uploaded content
        with tempfile.NamedTemporaryFile(delete=False, dir=upload_dir, suffix=Path(uploaded_file.name).suffix) as tmp_file:
            tmp_file.write(uploaded_file.getvalue())
            saved_paths.append(tmp_file.name)
    
    return saved_paths

def cleanup_temp_files(file_paths: List[str]):
    """Clean up temporary files"""
    for file_path in file_paths:
        try:
            os.unlink(file_path)
        except OSError:
            pass  # File might already be deleted

def get_supported_file_types() -> List[str]:
    """Get list of supported file types"""
    return [".pdf", ".txt", ".docx", ".doc"]

def validate_file_type(filename: str) -> bool:
    """Validate if file type is supported"""
    file_ext = Path(filename).suffix.lower()
    return file_ext in get_supported_file_types()
