#!/usr/bin/env python3
"""
Test script to check image classification confidence scores
"""
import sys
from pathlib import Path
from app.services.image_classifier import ImageClassifier

def test_image(image_path: str):
    """Test classification of a single image"""
    classifier = ImageClassifier()
    
    print(f"\n{'='*70}")
    print(f"Testing: {image_path}")
    print(f"{'='*70}")
    
    # Read image
    with open(image_path, 'rb') as f:
        image_bytes = f.read()
    
    # Test with different thresholds
    thresholds = [0.30, 0.40, 0.50, 0.60, 0.70]
    
    for threshold in thresholds:
        print(f"\n--- Testing with threshold: {threshold:.0%} ---")
        result = classifier.classify_image(image_bytes, min_confidence=threshold)
        
        if result:
            food_name, confidence = result
            print(f"✅ ACCEPTED: {food_name} (confidence: {confidence:.2%})")
        else:
            print(f"❌ REJECTED at {threshold:.0%} threshold")
    
    # Get raw predictions without threshold
    print(f"\n--- Raw Model Predictions (no threshold) ---")
    try:
        import numpy as np
        from PIL import Image
        import io
        
        img_array = classifier.preprocess_image(image_bytes)
        if img_array is not None:
            predictions = classifier.model.predict(img_array, verbose=0)
            pred_probs = predictions[0]
            
            top_indices = np.argsort(pred_probs)[::-1]
            print(f"Top 10 predictions:")
            for i in range(min(10, len(top_indices))):
                idx = top_indices[i]
                conf = float(pred_probs[idx])
                name = classifier.class_names[idx] if idx < len(classifier.class_names) else 'unknown'
                print(f"  {i+1}. {name}: {conf:.2%}")
    except Exception as e:
        print(f"Error getting raw predictions: {e}")

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python test_classification.py <image_path>")
        print("\nExample:")
        print("  python test_classification.py image_dateset/apple/Image_1.jpg")
        sys.exit(1)
    
    image_path = sys.argv[1]
    if not Path(image_path).exists():
        print(f"Error: Image not found: {image_path}")
        sys.exit(1)
    
    test_image(image_path)

