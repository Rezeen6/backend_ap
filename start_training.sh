#!/bin/bash

# Advanced Food Classifier Training Script
# This script trains a highly accurate food image classifier

echo "=========================================="
echo "Food Image Classifier - Advanced Training"
echo "=========================================="
echo ""

# Check if we're in the backend directory
if [ ! -f "train_food_classifier_advanced.py" ]; then
    echo "Error: Please run this script from the backend directory"
    echo "Usage: cd backend && ./start_training.sh"
    exit 1
fi

# Check if virtual environment exists
if [ -d "venv" ]; then
    echo "Activating virtual environment..."
    source venv/bin/activate
else
    echo "Warning: Virtual environment not found. Using system Python."
fi

# Check if TensorFlow is installed
echo "Checking dependencies..."
python -c "import tensorflow" 2>/dev/null
if [ $? -ne 0 ]; then
    echo "Error: TensorFlow is not installed!"
    echo "Installing TensorFlow..."
    pip install tensorflow scikit-learn
fi

# Check if dataset exists
if [ ! -d "image_dateset" ]; then
    echo "Error: Dataset directory 'image_dateset' not found!"
    exit 1
fi

echo ""
echo "Starting advanced training..."
echo "This will take 30-60 minutes (CPU) or 10-20 minutes (GPU)"
echo "Press Ctrl+C to stop training"
echo ""
sleep 2

# Run training
python train_food_classifier_advanced.py

echo ""
echo "Training completed!"
echo "Check models/ directory for the trained model"

