# Training the Food Image Classifier

This guide explains how to train a CNN model for accurate food image recognition.

## Prerequisites

1. **Install TensorFlow** (required for training):
   ```bash
   cd backend
   source venv/bin/activate
   pip install tensorflow
   ```

2. **Install scikit-learn** (for data splitting):
   ```bash
   pip install scikit-learn
   ```

## Training the Model

1. **Navigate to backend directory**:
   ```bash
   cd backend
   source venv/bin/activate
   ```

2. **Run the training script**:
   ```bash
   python train_food_classifier.py
   ```

## What the Training Does

1. **Loads Images**: Reads all images from `image_dateset/` directory (36 food classes, ~10 images each)
2. **Preprocesses**: Resizes to 224x224, normalizes pixel values
3. **Splits Data**: 80% training, 20% testing
4. **Data Augmentation**: Rotations, shifts, flips to improve generalization
5. **Trains CNN**: 4 convolutional blocks + dense layers
6. **Saves Model**: Saves to `models/food_classifier.h5` and `models/food_classifier_best.h5`

## Model Architecture

- **Input**: 224x224 RGB images
- **Convolutional Layers**: 4 blocks (32→64→128→128 filters)
- **Dense Layers**: 512 → 256 → num_classes
- **Output**: Softmax probabilities for each food class

## Expected Results

- **Training Time**: ~10-30 minutes (depending on CPU/GPU)
- **Target Accuracy**: >85% on test set
- **Model Size**: ~10-20 MB

## After Training

The trained model will be automatically used by the image recognition API. The improved classification will:

1. **Use ML Model** (if available): High accuracy CNN predictions
2. **Fallback to Improved Matching**: Better color/shape/texture features if model not available

## Troubleshooting

### "TensorFlow not available"
- Install TensorFlow: `pip install tensorflow`

### "No images found"
- Check that `image_dateset/` directory exists with food class subdirectories

### Low accuracy
- Add more training images per class
- Train for more epochs
- Adjust learning rate or model architecture

### Out of memory
- Reduce batch size in `train_food_classifier.py` (change `batch_size=32` to `batch_size=16`)

## Improving Accuracy

1. **Add More Images**: More training data = better accuracy
2. **Data Augmentation**: Already included (rotations, flips, etc.)
3. **Transfer Learning**: Can use pre-trained models (MobileNet, ResNet) for better results
4. **Hyperparameter Tuning**: Adjust learning rate, batch size, epochs

## Model Files

After training, you'll have:
- `models/food_classifier.h5` - Final trained model
- `models/food_classifier_best.h5` - Best model during training (highest validation accuracy)
- `models/class_names.json` - List of food class names

