"""
File validation module for OCR API.

Validates uploaded images for MIME type and size constraints.
"""
from fastapi import HTTPException, UploadFile
import magic

# Constants
MAX_FILE_SIZE = 10 * 1024 * 1024  # 10MB in bytes
ALLOWED_MIME_TYPES = {
    "image/jpeg",
    "image/jpg", 
    "image/png",
    "image/gif"
}


async def validate_image(file: UploadFile) -> bytes:
    """
    Validate uploaded image file for type and size.
    
    Args:
        file: FastAPI UploadFile object from multipart form data
        
    Returns:
        bytes: File content as bytes
        
    Raises:
        HTTPException: If validation fails (invalid type or size exceeded)
    """
    # Read file content into memory
    content = await file.read()
    file_size = len(content)
    
    # Validate file size
    if file_size > MAX_FILE_SIZE:
        raise HTTPException(
            status_code=413,
            detail=f"File size ({file_size / 1024 / 1024:.2f}MB) exceeds maximum allowed size (10MB)"
        )
    
    # Validate MIME type using python-magic
    mime = magic.from_buffer(content, mime=True)
    
    if mime not in ALLOWED_MIME_TYPES:
        raise HTTPException(
            status_code=415,
            detail=f"Unsupported file type: {mime}. Allowed types: {', '.join(ALLOWED_MIME_TYPES)}"
        )
    
    return content
