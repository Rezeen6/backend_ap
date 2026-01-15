"""
Image Recognition API Endpoint
Handles image upload and food recognition
"""
from fastapi import APIRouter, Depends, HTTPException, UploadFile, File
from sqlalchemy.orm import Session
from typing import Optional
from pydantic import BaseModel
from app.database import get_db
from app.models.user import User
from app.api.auth import get_current_user
from app.services.image_classifier import ImageClassifier
from app.services.food_nutrition_db import FoodNutritionDB
from app.schemas.meal import NutritionInfoSchema

router = APIRouter()

# Initialize services
classifier = ImageClassifier()
nutrition_db = FoodNutritionDB()


class ImageRecognitionResponse(BaseModel):
    """Response model for image recognition"""
    food_name: str
    confidence: float
    nutrition: NutritionInfoSchema
    quantity: float = 100.0  # Actual quantity used for calculation
    estimated_portion: Optional[float] = None  # Estimated portion from image analysis


@router.post("/recognize", response_model=ImageRecognitionResponse)
async def recognize_food_image(
    file: UploadFile = File(..., description="Image file (max 10MB)"),
    quantity: Optional[float] = None,
    estimate_portion: bool = True,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Recognize food from uploaded image and calculate nutrition.
    Automatically estimates portion size from image if estimate_portion is True.
    
    Args:
        file: Image file (JPEG, PNG, etc.)
        quantity: Quantity in grams (optional, will be estimated if not provided)
        estimate_portion: Whether to estimate portion size from image (default True)
        current_user: Authenticated user
        db: Database session
    
    Returns:
        Food name, confidence, nutrition information, and estimated portion
    """
    # Validate file type
    if not file.content_type or not file.content_type.startswith('image/'):
        raise HTTPException(
            status_code=400,
            detail="File must be an image (JPEG, PNG, etc.)"
        )
    
    try:
        # Read image bytes (need to read once, then reset for portion estimation)
        image_bytes = await file.read()
        
        if len(image_bytes) == 0:
            raise HTTPException(
                status_code=400,
                detail="Empty image file"
            )
        
        # Check file size (limit to 10MB)
        max_size = 10 * 1024 * 1024  # 10MB
        if len(image_bytes) > max_size:
            raise HTTPException(
                status_code=400,
                detail=f"Image file too large. Maximum size is {max_size / 1024 / 1024}MB. Your file is {len(image_bytes) / 1024 / 1024:.2f}MB"
            )
        
        # Classify image - STRICT matching: only identifies images matching training dataset
        # Confidence threshold (50%) ensures only well-matched images are identified
        # Lowered from 65% to accommodate models still training or with limited data
        result = classifier.classify_image(image_bytes, min_confidence=0.50)
        
        if result is None:
            raise HTTPException(
                status_code=400,
                detail="Image not recognized. The uploaded image does not match any food items in our training dataset. Please ensure the image is clear and shows a food item that matches our database."
            )
        
        food_name, confidence = result
        
        # Log successful classification
        print(f"✅ Successfully identified: {food_name} (confidence: {confidence:.2%})")
        
        # Estimate portion size from image if requested and quantity not provided
        estimated_portion = None
        if estimate_portion:
            try:
                estimated_portion = classifier.estimate_portion_size(image_bytes, food_name)
                # Use estimated portion if quantity not provided
                if quantity is None or quantity <= 0:
                    quantity = estimated_portion
            except Exception as e:
                print(f"Error estimating portion size: {e}")
                # Fallback to default if estimation fails
                if quantity is None or quantity <= 0:
                    quantity = 100.0
        
        # Use default quantity if still not set
        if quantity is None or quantity <= 0:
            quantity = 100.0
        
        # Validate quantity
        if quantity <= 0 or quantity > 10000:
            raise HTTPException(
                status_code=400,
                detail="Quantity must be between 0 and 10000 grams"
            )
        
        # Get nutrition information
        nutrition_data = nutrition_db.get_nutrition(food_name, quantity)
        
        if nutrition_data is None:
            raise HTTPException(
                status_code=404,
                detail=f"Nutrition data not found for {food_name}"
            )
        
        # Convert to NutritionInfoSchema
        nutrition = NutritionInfoSchema(
            calories=nutrition_data.get("calories", 0),
            protein=nutrition_data.get("protein", 0),
            carbohydrates=nutrition_data.get("carbohydrates", 0),
            fat=nutrition_data.get("fat", 0),
            fiber=nutrition_data.get("fiber", 0),
            sugar=nutrition_data.get("sugar"),
            sodium=nutrition_data.get("sodium"),
        )
        
        return ImageRecognitionResponse(
            food_name=food_name,
            confidence=confidence,
            nutrition=nutrition,
            quantity=quantity,
            estimated_portion=estimated_portion
        )
        
    except HTTPException:
        raise
    except Exception as e:
        import traceback
        print(f"Error recognizing image: {e}")
        print(f"Traceback: {traceback.format_exc()}")
        raise HTTPException(
            status_code=500,
            detail=f"Error processing image: {str(e)}"
        )


@router.get("/available-foods")
async def get_available_foods(
    current_user: User = Depends(get_current_user)
):
    """
    Get list of foods that can be recognized from images.
    
    Returns:
        List of available food names
    """
    foods = classifier.get_available_foods()
    return {"foods": foods, "count": len(foods)}

