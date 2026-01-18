"""
OCR service module using Google Cloud Vision API.

Handles text extraction from images with confidence scoring.
"""
from google.cloud import vision
from google.api_core import exceptions as google_exceptions
from fastapi import HTTPException
import logging

# Configure logging
logger = logging.getLogger(__name__)


class OCRService:
    """Google Cloud Vision OCR service wrapper."""
    
    def __init__(self):
        """Initialize Vision API client with Application Default Credentials."""
        try:
            self.client = vision.ImageAnnotatorClient()
            logger.info("Vision API client initialized successfully")
        except Exception as e:
            logger.error(f"Failed to initialize Vision API client: {e}")
            raise
    
    async def extract_text(self, image_bytes: bytes) -> tuple[str, float]:
        """
        Extract text from image using Google Cloud Vision API.
        
        Args:
            image_bytes: Image content as bytes
            
        Returns:
            tuple: (extracted_text, confidence_score)
            
        Raises:
            HTTPException: If OCR processing fails
        """
        try:
            # Create Vision API image object
            image = vision.Image(content=image_bytes)
            
            # Perform text detection
            response = self.client.text_detection(image=image)
            
            # Check for API errors
            if response.error.message:
                logger.error(f"Vision API error: {response.error.message}")
                raise HTTPException(
                    status_code=500,
                    detail=f"OCR processing failed: {response.error.message}"
                )
            
            # Extract text annotations
            texts = response.text_annotations
            
            # Handle no text found
            if not texts:
                logger.info("No text detected in image")
                return "", 0.0
            
            # First annotation contains full text
            extracted_text = texts[0].description.strip()
            
            # Calculate average confidence from all detected text blocks
            confidence = self._calculate_confidence(response)
            
            logger.info(f"Text extracted successfully. Length: {len(extracted_text)}, Confidence: {confidence:.2f}")
            
            return extracted_text, confidence
            
        except google_exceptions.GoogleAPIError as e:
            logger.error(f"Google API error during OCR: {e}")
            raise HTTPException(
                status_code=503,
                detail="OCR service temporarily unavailable"
            )
        except HTTPException:
            raise
        except Exception as e:
            logger.error(f"Unexpected error during OCR: {e}")
            raise HTTPException(
                status_code=500,
                detail="Internal server error during text extraction"
            )
    
    def _calculate_confidence(self, response) -> float:
        """
        Calculate average confidence score from Vision API response.
        
        Args:
            response: Vision API response object
            
        Returns:
            float: Average confidence score (0.0 to 1.0)
        """
        # If we have full text annotation with pages
        if response.full_text_annotation and response.full_text_annotation.pages:
            confidences = []
            
            for page in response.full_text_annotation.pages:
                for block in page.blocks:
                    confidences.append(block.confidence)
            
            if confidences:
                return sum(confidences) / len(confidences)
        
        # Fallback: use default high confidence if structure not available
        # Vision API is generally very accurate
        return 0.95


# Global OCR service instance
ocr_service = OCRService()
