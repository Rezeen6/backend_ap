# Installing Image Recognition Dependencies

The image recognition feature works with minimal dependencies, but for better accuracy, you should install optional packages.

## Minimal Installation (Basic Functionality)

The backend will run with just these packages (already in requirements.txt):
```bash
pip install Pillow python-multipart
```

This uses basic PIL-based color matching, which works but has limited accuracy.

## Recommended Installation (Better Accuracy)

For better image recognition, install OpenCV:

```bash
pip install opencv-python==4.8.1.78
```

This enables HSV color space analysis and better image processing.

## Full Installation (Best Accuracy)

For the best results, install both OpenCV and TensorFlow:

```bash
pip install opencv-python==4.8.1.78 tensorflow==2.15.0
```

Then train and add a TensorFlow model at `backend/models/food_classifier.h5` for ML-based classification.

## Quick Install All

```bash
cd backend
pip install -r requirements.txt
pip install opencv-python==4.8.1.78
```

The backend will automatically detect which packages are available and use the best method:
1. TensorFlow model (if available) - Best accuracy
2. OpenCV color matching (if cv2 available) - Good accuracy  
3. PIL color matching (fallback) - Basic functionality

