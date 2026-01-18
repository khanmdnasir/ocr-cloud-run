"""
FastAPI application for serverless OCR service.

Provides REST API endpoint for text extraction from images using Google Cloud Vision.
"""
from fastapi import FastAPI, File, UploadFile, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
import time
import logging
from typing import Dict, Any

from app.validators import validate_image
from app.ocr import ocr_service

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Initialize FastAPI app
app = FastAPI(
    title="OCR Cloud Run API",
    description="Serverless OCR API using Google Cloud Vision",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

# Add CORS middleware for web clients
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Configure appropriately for production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/health")
async def health_check() -> Dict[str, str]:
    """
    Health check endpoint for Cloud Run.
    
    Returns:
        dict: Health status
    """
    return {"status": "healthy", "service": "ocr-api"}


@app.post("/extract-text")
async def extract_text(image: UploadFile = File(...)) -> JSONResponse:
    """
    Extract text from uploaded image using OCR.
    
    Args:
        image: Uploaded image file (JPG, JPEG, PNG, GIF)
        
    Returns:
        JSONResponse: Extracted text with metadata
        
    Response format:
        {
            "success": true,
            "text": "extracted text content",
            "confidence": 0.95,
            "processing_time_ms": 1234
        }
        
    Raises:
        HTTPException: For validation or processing errors
    """
    start_time = time.time()
    
    try:
        logger.info(f"Processing image: {image.filename}, content_type: {image.content_type}")
        
        # Validate image file
        image_bytes = await validate_image(image)
        
        # Extract text using OCR
        extracted_text, confidence = await ocr_service.extract_text(image_bytes)
        
        # Calculate processing time
        processing_time_ms = int((time.time() - start_time) * 1000)
        
        # Build response
        response_data = {
            "success": True,
            "text": extracted_text,
            "confidence": round(confidence, 2),
            "processing_time_ms": processing_time_ms
        }
        
        logger.info(f"Successfully processed image in {processing_time_ms}ms")
        
        return JSONResponse(
            status_code=200,
            content=response_data
        )
        
    except HTTPException:
        # Re-raise HTTP exceptions from validators or OCR service
        raise
        
    except Exception as e:
        logger.error(f"Unexpected error processing image: {e}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail="Internal server error"
        )


@app.exception_handler(HTTPException)
async def http_exception_handler(request, exc: HTTPException) -> JSONResponse:
    """
    Custom exception handler for consistent error responses.
    
    Args:
        request: FastAPI request object
        exc: HTTPException instance
        
    Returns:
        JSONResponse: Formatted error response
    """
    return JSONResponse(
        status_code=exc.status_code,
        content={
            "success": False,
            "error": exc.detail,
            "status_code": exc.status_code
        }
    )


if __name__ == "__main__":
    import uvicorn
    
    # Run with uvicorn for local development
    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=8080,
        reload=True,
        log_level="info"
    )
