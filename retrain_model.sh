#!/bin/bash
# Script to retrain the food classifier model

cd "$(dirname "$0")"
source venv/bin/activate

echo "=========================================="
echo "Retraining Food Classifier Model"
echo "=========================================="
echo ""
echo "This will train a new model using your image_dateset/"
echo "Training may take 30-60 minutes..."
echo ""
read -p "Press Enter to continue or Ctrl+C to cancel..."

echo ""
echo "Starting training..."
python train_food_classifier_advanced.py

echo ""
echo "=========================================="
echo "Training Complete!"
echo "=========================================="
echo ""
echo "The backend will automatically reload and use the new model."
echo "Test it by uploading an image from your mobile app."

