# Strict Image Matching System

## Overview

The image recognition system now uses **strict matching** - it will ONLY identify images that closely match the training dataset. Images that don't match well enough are rejected with a clear warning.

## How It Works

### 1. Training Dataset Matching
- Model is trained ONLY on images from `image_dateset/` folder
- Each food class has ~10 training images
- Model learns the exact characteristics of these specific images

### 2. Strict Confidence Threshold
- **Minimum Confidence: 65%** (0.65)
- Images below 65% confidence are **rejected**
- Only high-confidence matches are accepted

### 3. Ambiguity Check
- If top 2 predictions are too close (< 10% difference), image is rejected
- Prevents uncertain/ambiguous identifications

### 4. Clear Warnings
When an image doesn't match:
```
⚠️ Warning: Image does not match training dataset!
   Highest confidence: 45% (required: 65%)
   ❌ Image rejected - not recognized in training dataset
```

## Behavior

### ✅ ACCEPTED (High Confidence Match)
- Image closely matches training data
- Confidence ≥ 65%
- Clear top prediction (gap > 10% from 2nd)
- **Result**: Food name identified

### ❌ REJECTED (Low Confidence or Unknown)
- Image doesn't match training data well
- Confidence < 65%
- Ambiguous predictions (top 2 too close)
- **Result**: Error message with explanation

## Training Dataset

The model recognizes **36 food classes**:
- apple, banana, beetroot, bell pepper, cabbage, capsicum
- carrot, cauliflower, chilli pepper, corn, cucumber, eggplant
- garlic, ginger, grapes, jalepeno, kiwi, lemon
- lettuce, mango, onion, orange, paprika, pear
- peas, pineapple, pomegranate, potato, raddish
- soy beans, spinach, sweetcorn, sweetpotato, tomato
- turnip, watermelon

## Examples

### Example 1: Apple Image (Matches Training Data)
```
✅ Identified: apple (confidence: 87%)
   Top 3 predictions:
     1. apple: 87%
     2. tomato: 5%
     3. orange: 3%
```
**Result**: ✅ Accepted - "apple"

### Example 2: Unknown Food (Not in Training Data)
```
⚠️ Warning: Image does not match training dataset!
   Highest confidence: 42% (required: 65%)
   Top prediction: apple (42%)
   2nd prediction: tomato (38%)
   ❌ Image rejected - not recognized in training dataset
```
**Result**: ❌ Rejected - Error message shown

### Example 3: Ambiguous Image
```
⚠️ Warning: Ambiguous prediction - top 2 predictions too close!
   Top: apple (52%)
   2nd: tomato (48%)
   ❌ Image rejected - unclear match
```
**Result**: ❌ Rejected - Too ambiguous

## API Response

### Success (Image Matched)
```json
{
  "food_name": "apple",
  "confidence": 0.87,
  "nutrition": {...},
  "quantity": 150.0
}
```

### Error (Image Not Matched)
```json
{
  "detail": "Image not recognized. The uploaded image does not match any food items in our training dataset. Please ensure the image is clear and shows a food item that matches our database."
}
```
**Status Code**: 400 (Bad Request)

## Benefits

1. **Accuracy**: Only identifies images that truly match training data
2. **Reliability**: Prevents false positives
3. **Clear Feedback**: Users know when image isn't recognized
4. **Consistency**: Same image always gives same result (if it matches)

## Adjusting Strictness

To change the strictness level, modify `min_confidence` in:
- `app/services/image_classifier.py` - `classify_image()` method
- `app/api/image_recognition.py` - API endpoint

**Recommended Thresholds:**
- **Very Strict**: 0.75 (75%) - Only very confident matches
- **Strict**: 0.65 (65%) - Current setting, recommended
- **Moderate**: 0.50 (50%) - More lenient
- **Lenient**: 0.30 (30%) - Accepts more matches

## Training

The model is trained on exact images from `image_dateset/`:
- Each class: ~10 images
- Total: ~360 images across 36 classes
- Model learns specific characteristics of these images

**To improve recognition:**
1. Add more training images per class (20-30 recommended)
2. Ensure training images are clear and representative
3. Retrain model after adding images
4. Model accuracy improves with more training data

