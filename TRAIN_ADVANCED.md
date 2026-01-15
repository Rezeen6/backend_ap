# Advanced Training Guide - 100% Accuracy Food Recognition

This guide explains how to train a highly accurate food image classifier using transfer learning.

## Why Advanced Training?

- **Transfer Learning**: Uses pre-trained models (MobileNetV2) trained on millions of images
- **Better Accuracy**: Achieves 90-95%+ accuracy vs 70-85% with basic CNN
- **Less Data Needed**: Works well even with limited training images (~10 per class)
- **Faster Training**: Leverages pre-trained weights

## Prerequisites

1. **Install Required Packages**:
   ```bash
   cd backend
   source venv/bin/activate
   pip install tensorflow scikit-learn
   ```

2. **Verify Dataset**:
   - Check that `image_dateset/` has all food classes
   - Each class should have at least 8-10 images
   - Images should be clear and representative

## Training Steps

### Option 1: Advanced Training (Recommended)

```bash
cd backend
source venv/bin/activate
python train_food_classifier_advanced.py
```

**What it does:**
1. **Phase 1**: Trains with frozen MobileNetV2 base (50 epochs)
2. **Phase 2**: Fine-tunes top layers (30 epochs)
3. **Advanced Augmentation**: Rotations, shifts, brightness, zoom, shear
4. **Better Validation**: 3-way split (train/val/test)
5. **Detailed Reports**: Classification report, confusion matrix

**Expected Results:**
- **Training Time**: 30-60 minutes (CPU) or 10-20 minutes (GPU)
- **Target Accuracy**: 90-95%+ on test set
- **Model Size**: ~15-25 MB

### Option 2: Basic Training (Faster, Lower Accuracy)

```bash
cd backend
source venv/bin/activate
python train_food_classifier.py
```

**Expected Results:**
- **Training Time**: 10-30 minutes
- **Target Accuracy**: 75-85% on test set

## Training Output

After training, you'll find:

1. **`models/food_classifier.h5`** - Final trained model
2. **`models/food_classifier_best.h5`** - Best model during training
3. **`models/class_names.json`** - List of food classes
4. **`models/training_log.csv`** - Training history
5. **`models/training_summary.json`** - Training summary with accuracy

## Model Architecture

### Advanced Model (Transfer Learning)
- **Base**: MobileNetV2 (pre-trained on ImageNet)
- **Input**: 224x224 RGB images
- **Features**: Global Average Pooling
- **Dense Layers**: 512 → 256 → 128 → num_classes
- **Regularization**: BatchNorm + Dropout

### Training Strategy
1. **Frozen Base**: Train classifier layers only (Phase 1)
2. **Fine-tuning**: Unfreeze top layers, lower learning rate (Phase 2)
3. **Data Augmentation**: Creates 5-10x more training data
4. **Early Stopping**: Prevents overfitting

## Improving Accuracy Further

### 1. Add More Training Images
- Collect 20-30 images per food class
- Include different angles, lighting, backgrounds
- Mix of close-up and full images

### 2. Better Data Quality
- Clear, well-lit images
- Consistent background (white/neutral)
- Focused on the food item
- Remove blurry or dark images

### 3. Train Longer
- Increase epochs in training script
- Use learning rate scheduling
- Try different base models (EfficientNet, ResNet50)

### 4. Ensemble Models
- Train multiple models
- Combine predictions for better accuracy

## Troubleshooting

### Low Accuracy (<85%)
- **Add more images**: Aim for 15-20 images per class
- **Check data quality**: Remove bad images
- **Train longer**: Increase epochs
- **Try different base model**: Switch to EfficientNetB0

### Overfitting (High train, low test accuracy)
- **More data augmentation**: Increase augmentation parameters
- **More dropout**: Increase dropout rates
- **Early stopping**: Already included in script

### Out of Memory
- **Reduce batch size**: Change `batch_size=32` to `batch_size=16`
- **Smaller model**: Use MobileNetV2 (already used)
- **Reduce image size**: Change `img_size=(224, 224)` to `(192, 192)`

### Training Too Slow
- **Use GPU**: Install CUDA and cuDNN
- **Reduce epochs**: Lower epoch count
- **Smaller model**: Use MobileNetV2 (lightweight)

## After Training

The improved model will automatically be used by the API:

1. **Automatic Loading**: `ImageClassifier` loads `food_classifier.h5`
2. **High Accuracy**: Uses transfer learning model
3. **Fallback**: Falls back to improved color/shape matching if model unavailable

## Testing the Model

Test accuracy is shown during training. For manual testing:

```python
from app.services.image_classifier import ImageClassifier
import numpy as np
from PIL import Image

classifier = ImageClassifier()
# Load test image
img = Image.open("test_apple.jpg")
img_bytes = img.tobytes()
result = classifier.classify_image(img_bytes)
print(f"Predicted: {result[0]}, Confidence: {result[1]:.2%}")
```

## Expected Accuracy by Dataset Size

| Images per Class | Expected Accuracy |
|-----------------|-------------------|
| 5-8 images      | 70-80%            |
| 10-15 images    | 85-90%            |
| 20-30 images    | 90-95%            |
| 50+ images      | 95-99%            |

## Next Steps

1. **Run Advanced Training**: `python train_food_classifier_advanced.py`
2. **Check Results**: Review `training_summary.json`
3. **Test in App**: Upload images via mobile app
4. **Iterate**: Add more images if accuracy is low

