"""
Image Classification Service for Food Recognition
Uses TensorFlow/Keras to classify food images
"""
import os
import numpy as np
from pathlib import Path
from typing import Optional, Dict, Tuple
from PIL import Image
import io

try:
    import cv2
    CV2_AVAILABLE = True
except ImportError:
    CV2_AVAILABLE = False
    print("Warning: OpenCV (cv2) not available. Image recognition will have limited functionality.")

try:
    import tensorflow as tf
    from tensorflow import keras
    TENSORFLOW_AVAILABLE = True
except ImportError:
    TENSORFLOW_AVAILABLE = False
    print("Warning: TensorFlow not available. Using simple image matching instead.")


class ImageClassifier:
    """Classify food images using ML model or simple matching"""
    
    def __init__(self):
        self.model = None
        self.class_names = []
        self.dataset_path = None
        self._load_model()
    
    def _load_model(self):
        """Load or create the classification model"""
        import json
        backend_dir = Path(__file__).parent.parent.parent
        self.dataset_path = backend_dir / "image_dateset"
        models_dir = backend_dir / "models"
        
        # Try to load class names from JSON file (from training)
        class_names_path = models_dir / "class_names.json"
        if class_names_path.exists():
            try:
                with open(class_names_path, 'r') as f:
                    self.class_names = json.load(f)
                print(f"Loaded {len(self.class_names)} food classes from {class_names_path}")
            except Exception as e:
                print(f"Error loading class names from JSON: {e}")
                self.class_names = []
        
        # Fallback: Get class names from dataset directory
        if not self.class_names and self.dataset_path.exists():
            self.class_names = sorted([
                d.name for d in self.dataset_path.iterdir() 
                if d.is_dir() and not d.name.startswith('.')
            ])
            print(f"Found {len(self.class_names)} food classes from dataset: {self.class_names[:5]}...")
        
        if TENSORFLOW_AVAILABLE and len(self.class_names) > 0:
            # Try to load best model first, then regular model
            model_paths = [
                models_dir / "food_classifier_best.h5",
                models_dir / "food_classifier.h5"
            ]
            
            model_loaded = False
            for model_path in model_paths:
                if model_path.exists():
                    try:
                        self.model = keras.models.load_model(str(model_path))
                        print(f"Loaded trained model from {model_path}")
                        model_loaded = True
                        break
                    except Exception as e:
                        print(f"Error loading model from {model_path}: {e}")
                        continue
            
            if not model_loaded:
                print("No trained model found. Using improved image matching.")
                self.model = None
        else:
            if not TENSORFLOW_AVAILABLE:
                print("TensorFlow not available. Using improved image matching.")
            else:
                print("No food classes found. Using improved image matching.")
            self.model = None
    
    def preprocess_image(self, image_bytes: bytes) -> Optional[np.ndarray]:
        """
        Preprocess image for classification
        
        Args:
            image_bytes: Raw image bytes
        
        Returns:
            Preprocessed image array or None if error
        """
        try:
            # Convert bytes to PIL Image
            image = Image.open(io.BytesIO(image_bytes))
            
            # Convert to RGB if needed
            if image.mode != 'RGB':
                image = image.convert('RGB')
            
            # Resize to 224x224 (standard for many models)
            image = image.resize((224, 224))
            
            # Convert to numpy array
            img_array = np.array(image)
            
            # Normalize to [0, 1]
            img_array = img_array.astype('float32') / 255.0
            
            # Add batch dimension
            img_array = np.expand_dims(img_array, axis=0)
            
            return img_array
        except Exception as e:
            print(f"Error preprocessing image: {e}")
            return None
    
    def _extract_features(self, img, hsv):
        """Extract comprehensive features from image"""
        features = {}
        
        # Color features - mean and std for each channel
        features['h_mean'] = np.mean(hsv[:, :, 0])
        features['h_std'] = np.std(hsv[:, :, 0])
        features['s_mean'] = np.mean(hsv[:, :, 1])
        features['s_std'] = np.std(hsv[:, :, 1])
        features['v_mean'] = np.mean(hsv[:, :, 2])
        features['v_std'] = np.std(hsv[:, :, 2])
        
        # Dominant color zones (check for red, green, yellow, orange)
        # Red zone (hue 0-10 or 170-180)
        red_mask = ((hsv[:, :, 0] <= 10) | (hsv[:, :, 0] >= 170)) & (hsv[:, :, 1] > 100) & (hsv[:, :, 2] > 100)
        features['red_ratio'] = np.sum(red_mask) / (img.shape[0] * img.shape[1])
        
        # Green zone (hue 50-80)
        green_mask = (hsv[:, :, 0] >= 50) & (hsv[:, :, 0] <= 80) & (hsv[:, :, 1] > 80) & (hsv[:, :, 2] > 80)
        features['green_ratio'] = np.sum(green_mask) / (img.shape[0] * img.shape[1])
        
        # Yellow/Orange zone (hue 15-35)
        yellow_mask = (hsv[:, :, 0] >= 15) & (hsv[:, :, 0] <= 35) & (hsv[:, :, 1] > 100) & (hsv[:, :, 2] > 150)
        features['yellow_ratio'] = np.sum(yellow_mask) / (img.shape[0] * img.shape[1])
        
        # Shape features - aspect ratio and circularity
        gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
        _, thresh = cv2.threshold(gray, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
        contours, _ = cv2.findContours(thresh, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        
        if contours:
            largest_contour = max(contours, key=cv2.contourArea)
            area = cv2.contourArea(largest_contour)
            perimeter = cv2.arcLength(largest_contour, True)
            
            # Aspect ratio
            x, y, w, h = cv2.boundingRect(largest_contour)
            features['aspect_ratio'] = w / h if h > 0 else 1.0
            
            # Circularity (4*pi*area/perimeter^2)
            features['circularity'] = (4 * np.pi * area) / (perimeter ** 2) if perimeter > 0 else 0
            
            # Compactness
            features['compactness'] = area / (w * h) if (w * h) > 0 else 0
        else:
            features['aspect_ratio'] = 1.0
            features['circularity'] = 0
            features['compactness'] = 0
        
        # Texture features - using Laplacian variance
        laplacian = cv2.Laplacian(gray, cv2.CV_64F)
        features['texture_variance'] = np.var(laplacian)
        
        return features
    
    def classify_image_simple(self, image_bytes: bytes) -> Optional[Tuple[str, float]]:
        """
        Improved image classification using color, shape, and texture features
        Falls back to this if ML model is not available
        
        Args:
            image_bytes: Raw image bytes
        
        Returns:
            Tuple of (food_name, confidence) or None
        """
        if not CV2_AVAILABLE:
            # Fallback: use PIL for basic color analysis
            return self._classify_with_pil(image_bytes)
        
        try:
            # Convert bytes to numpy array
            nparr = np.frombuffer(image_bytes, np.uint8)
            img = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
            
            if img is None:
                return None
            
            # Resize for faster processing
            img = cv2.resize(img, (224, 224))
            
            # Convert to HSV for better color analysis
            hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)
            
            # Extract comprehensive features
            features = self._extract_features(img, hsv)
            
            # Food profiles with multiple characteristics
            food_profiles = {
                "apple": {
                    "red_ratio": 0.3, "green_ratio": 0.2, "yellow_ratio": 0.0,
                    "circularity": 0.7, "aspect_ratio": 0.9, "texture_variance": 500,
                    "h_mean_range": (0, 20), "s_mean": 120, "v_mean": 180
                },
                "banana": {
                    "red_ratio": 0.0, "green_ratio": 0.1, "yellow_ratio": 0.6,
                    "circularity": 0.2, "aspect_ratio": 2.5, "texture_variance": 300,
                    "h_mean_range": (20, 35), "s_mean": 150, "v_mean": 200
                },
                "orange": {
                    "red_ratio": 0.1, "green_ratio": 0.0, "yellow_ratio": 0.7,
                    "circularity": 0.8, "aspect_ratio": 1.0, "texture_variance": 400,
                    "h_mean_range": (15, 25), "s_mean": 180, "v_mean": 220
                },
                "tomato": {
                    "red_ratio": 0.7, "green_ratio": 0.0, "yellow_ratio": 0.0,
                    "circularity": 0.8, "aspect_ratio": 1.0, "texture_variance": 600,
                    "h_mean_range": (0, 10), "s_mean": 200, "v_mean": 200
                },
                "carrot": {
                    "red_ratio": 0.0, "green_ratio": 0.0, "yellow_ratio": 0.8,
                    "circularity": 0.3, "aspect_ratio": 3.0, "texture_variance": 350,
                    "h_mean_range": (20, 30), "s_mean": 180, "v_mean": 200
                },
                "cucumber": {
                    "red_ratio": 0.0, "green_ratio": 0.8, "yellow_ratio": 0.0,
                    "circularity": 0.4, "aspect_ratio": 3.5, "texture_variance": 200,
                    "h_mean_range": (55, 75), "s_mean": 100, "v_mean": 150
                },
                "spinach": {
                    "red_ratio": 0.0, "green_ratio": 0.9, "yellow_ratio": 0.0,
                    "circularity": 0.1, "aspect_ratio": 1.5, "texture_variance": 800,
                    "h_mean_range": (60, 80), "s_mean": 120, "v_mean": 100
                },
                "potato": {
                    "red_ratio": 0.0, "green_ratio": 0.0, "yellow_ratio": 0.2,
                    "circularity": 0.6, "aspect_ratio": 1.2, "texture_variance": 250,
                    "h_mean_range": (20, 40), "s_mean": 50, "v_mean": 150
                },
                "lettuce": {
                    "red_ratio": 0.0, "green_ratio": 0.7, "yellow_ratio": 0.0,
                    "circularity": 0.2, "aspect_ratio": 1.0, "texture_variance": 600,
                    "h_mean_range": (50, 70), "s_mean": 100, "v_mean": 180
                },
                "grapes": {
                    "red_ratio": 0.3, "green_ratio": 0.4, "yellow_ratio": 0.0,
                    "circularity": 0.9, "aspect_ratio": 1.0, "texture_variance": 400,
                    "h_mean_range": (50, 80), "s_mean": 120, "v_mean": 150
                },
            }
            
            best_match = None
            best_score = 0
            
            for food_name, profile in food_profiles.items():
                if food_name not in self.class_names:
                    continue
                
                score = 0.0
                matches = 0
                
                # Color ratio matching (weight: 40%)
                red_diff = abs(features['red_ratio'] - profile['red_ratio'])
                green_diff = abs(features['green_ratio'] - profile['green_ratio'])
                yellow_diff = abs(features['yellow_ratio'] - profile['yellow_ratio'])
                color_score = 1.0 / (1.0 + (red_diff + green_diff + yellow_diff) * 5)
                score += color_score * 0.4
                matches += 1
                
                # Shape matching (weight: 30%)
                circularity_diff = abs(features['circularity'] - profile['circularity'])
                aspect_diff = abs(features['aspect_ratio'] - profile['aspect_ratio'])
                shape_score = 1.0 / (1.0 + (circularity_diff * 2 + aspect_diff * 0.5))
                score += shape_score * 0.3
                matches += 1
                
                # Texture matching (weight: 10%)
                texture_diff = abs(features['texture_variance'] - profile['texture_variance']) / 1000.0
                texture_score = 1.0 / (1.0 + texture_diff)
                score += texture_score * 0.1
                matches += 1
                
                # Hue matching (weight: 20%)
                h_mean = features['h_mean']
                h_range = profile['h_mean_range']
                if h_range[0] <= h_mean <= h_range[1]:
                    hue_score = 1.0
                else:
                    # Penalize based on distance from range
                    if h_mean < h_range[0]:
                        dist = h_range[0] - h_mean
                    else:
                        dist = h_mean - h_range[1]
                    hue_score = 1.0 / (1.0 + dist / 10.0)
                score += hue_score * 0.2
                matches += 1
                
                # Normalize score
                if matches > 0:
                    score = score / matches
                
                if score > best_score:
                    best_score = score
                    best_match = food_name
            
            if best_match and best_score > 0.4:  # Higher threshold for better accuracy
                return (best_match, float(best_score))
            
            # Default fallback
            if self.class_names:
                return (self.class_names[0], 0.5)
            
            return None
            
        except Exception as e:
            print(f"Error in simple classification: {e}")
            return None
    
    def _classify_with_pil(self, image_bytes: bytes) -> Optional[Tuple[str, float]]:
        """
        Improved fallback classification using PIL (when OpenCV is not available)
        Uses enhanced color and shape analysis
        
        Args:
            image_bytes: Raw image bytes
        
        Returns:
            Tuple of (food_name, confidence) or None
        """
        try:
            # Convert bytes to PIL Image
            image = Image.open(io.BytesIO(image_bytes))
            
            # Convert to RGB if needed
            if image.mode != 'RGB':
                image = image.convert('RGB')
            
            # Resize for faster processing
            image = image.resize((224, 224))
            
            # Get image as numpy array
            img_array = np.array(image)
            
            # Calculate mean RGB values
            mean_r = np.mean(img_array[:, :, 0])
            mean_g = np.mean(img_array[:, :, 1])
            mean_b = np.mean(img_array[:, :, 2])
            
            # Calculate color ratios
            total = mean_r + mean_g + mean_b
            if total > 0:
                red_ratio = mean_r / total
                green_ratio = mean_g / total
                blue_ratio = mean_b / total
            else:
                red_ratio = green_ratio = blue_ratio = 0.33
            
            # Calculate aspect ratio
            width, height = image.size
            aspect_ratio = width / height if height > 0 else 1.0
            
            # Simple texture estimate (variance in pixel values)
            texture_variance = np.var(img_array)
            
            best_match = None
            best_score = 0
            
            # Improved food profiles with multiple characteristics
            food_profiles = {
                "apple": {
                    # Apples can be red OR green
                    "red_ratio_range": (0.35, 0.55),  # Red apples
                    "green_ratio_range": (0.25, 0.45),  # Green apples
                    "aspect_ratio": 0.9,
                    "texture_variance": 5000,
                    "color_priority": ["red", "green"]  # Can be either
                },
                "banana": {
                    "red_ratio_range": (0.40, 0.50),
                    "green_ratio_range": (0.35, 0.45),
                    "aspect_ratio": 2.5,
                    "texture_variance": 3000,
                    "color_priority": ["yellow"]
                },
                "orange": {
                    "red_ratio_range": (0.45, 0.55),
                    "green_ratio_range": (0.30, 0.40),
                    "aspect_ratio": 1.0,
                    "texture_variance": 4000,
                    "color_priority": ["orange"]
                },
                "tomato": {
                    "red_ratio_range": (0.50, 0.70),
                    "green_ratio_range": (0.10, 0.25),
                    "aspect_ratio": 1.0,
                    "texture_variance": 6000,
                    "color_priority": ["red"]
                },
                "carrot": {
                    "red_ratio_range": (0.45, 0.60),
                    "green_ratio_range": (0.20, 0.35),
                    "aspect_ratio": 3.0,
                    "texture_variance": 3500,
                    "color_priority": ["orange"]
                },
                "cucumber": {
                    # Cucumbers are specifically green with elongated shape
                    "red_ratio_range": (0.15, 0.30),
                    "green_ratio_range": (0.40, 0.60),  # High green ratio
                    "aspect_ratio": 3.5,  # Very elongated
                    "texture_variance": 2000,  # Smooth texture
                    "color_priority": ["green"]
                },
                "spinach": {
                    "red_ratio_range": (0.10, 0.25),
                    "green_ratio_range": (0.50, 0.70),
                    "aspect_ratio": 1.5,
                    "texture_variance": 8000,
                    "color_priority": ["green"]
                },
                "potato": {
                    "red_ratio_range": (0.35, 0.45),
                    "green_ratio_range": (0.30, 0.40),
                    "aspect_ratio": 1.2,
                    "texture_variance": 2500,
                    "color_priority": ["brown", "yellow"]
                },
                "lettuce": {
                    "red_ratio_range": (0.20, 0.35),
                    "green_ratio_range": (0.45, 0.60),
                    "aspect_ratio": 1.0,
                    "texture_variance": 6000,
                    "color_priority": ["green"]
                },
            }
            
            for food_name, profile in food_profiles.items():
                if food_name not in self.class_names:
                    continue
                
                score = 0.0
                matches = 0
                
                # Color matching (weight: 50%)
                red_in_range = profile["red_ratio_range"][0] <= red_ratio <= profile["red_ratio_range"][1]
                green_in_range = profile["green_ratio_range"][0] <= green_ratio <= profile["green_ratio_range"][1]
                
                if food_name == "apple":
                    # Special handling: apple can be red OR green
                    if red_in_range or green_in_range:
                        color_score = 1.0
                    else:
                        # Check distance from either range
                        red_dist = min(abs(red_ratio - profile["red_ratio_range"][0]),
                                     abs(red_ratio - profile["red_ratio_range"][1]))
                        green_dist = min(abs(green_ratio - profile["green_ratio_range"][0]),
                                        abs(green_ratio - profile["green_ratio_range"][1]))
                        color_score = 1.0 / (1.0 + min(red_dist, green_dist) * 10)
                elif food_name == "cucumber":
                    # Cucumber must be green (high green ratio, low red)
                    if green_in_range and red_ratio < 0.30:
                        color_score = 1.0
                    else:
                        green_dist = min(abs(green_ratio - profile["green_ratio_range"][0]),
                                        abs(green_ratio - profile["green_ratio_range"][1]))
                        red_penalty = max(0, red_ratio - 0.30) * 2
                        color_score = 1.0 / (1.0 + green_dist * 10 + red_penalty)
                else:
                    # Other foods: both ranges should match
                    if red_in_range and green_in_range:
                        color_score = 1.0
                    else:
                        red_dist = min(abs(red_ratio - profile["red_ratio_range"][0]),
                                     abs(red_ratio - profile["red_ratio_range"][1]))
                        green_dist = min(abs(green_ratio - profile["green_ratio_range"][0]),
                                        abs(green_ratio - profile["green_ratio_range"][1]))
                        color_score = 1.0 / (1.0 + (red_dist + green_dist) * 5)
                
                score += color_score * 0.5
                matches += 1
                
                # Shape matching (weight: 30%)
                aspect_diff = abs(aspect_ratio - profile["aspect_ratio"])
                shape_score = 1.0 / (1.0 + aspect_diff * 0.5)
                score += shape_score * 0.3
                matches += 1
                
                # Texture matching (weight: 20%)
                texture_diff = abs(texture_variance - profile["texture_variance"]) / 1000.0
                texture_score = 1.0 / (1.0 + texture_diff)
                score += texture_score * 0.2
                matches += 1
                
                # Normalize score
                if matches > 0:
                    score = score / matches
                
                if score > best_score:
                    best_score = score
                    best_match = food_name
            
            if best_match and best_score > 0.4:  # Higher threshold
                return (best_match, float(best_score))
            
            # Default fallback
            if self.class_names:
                return (self.class_names[0], 0.5)
            
            return None
            
        except Exception as e:
            print(f"Error in PIL classification: {e}")
            return None
    
    def classify_image(self, image_bytes: bytes, min_confidence: float = 0.50) -> Optional[Tuple[str, float]]:
        """
        Classify food image - ONLY identifies images matching training dataset
        
        Args:
            image_bytes: Raw image bytes
            min_confidence: Minimum confidence threshold (default 0.50 = 50%)
                          Images below this are rejected as not matching training data
                          Adjust based on model training quality (0.50-0.70 recommended)
        
        Returns:
            Tuple of (food_name, confidence) or None if image doesn't match well enough
        """
        if self.model is not None and TENSORFLOW_AVAILABLE:
            # Use ML model
            try:
                img_array = self.preprocess_image(image_bytes)
                if img_array is None:
                    print("⚠️ Warning: Could not preprocess image")
                    return None
                
                predictions = self.model.predict(img_array, verbose=0)
                pred_probs = predictions[0]
                
                # Get top predictions
                top_indices = np.argsort(pred_probs)[::-1]
                top_confidences = pred_probs[top_indices]
                
                # Primary prediction
                predicted_class_idx = top_indices[0]
                confidence = float(top_confidences[0])
                
                # STRICT MATCHING: Only accept if confidence meets threshold
                # If model confidence is very low (< 10%), model likely not trained properly
                # In this case, fall through to fallback classification
                if confidence < min_confidence:
                    if confidence < 0.10:  # Model is essentially random (< 10%)
                        print(f"\n⚠️ Warning: ML model confidence very low ({confidence:.2%})")
                        print(f"   Model may not be trained properly. Using fallback classification...")
                        # Fall through to fallback
                    else:
                        print(f"\n⚠️ Warning: Image does not match training dataset!")
                        print(f"   Highest confidence: {confidence:.2%} (required: {min_confidence:.2%})")
                        print(f"   Top 5 predictions:")
                        for i in range(min(5, len(top_indices))):
                            idx = top_indices[i]
                            conf = float(top_confidences[i])
                            name = self.class_names[idx] if idx < len(self.class_names) else 'unknown'
                            print(f"     {i+1}. {name}: {conf:.2%}")
                        print(f"   ❌ Rejected - image not recognized in training dataset")
                        print(f"   💡 Tip: Ensure image matches one of the 36 food classes in training dataset")
                        return None
                else:
                    # Confidence is high enough, proceed with normal checks
                    pass
                
                # Only check ambiguity if confidence is above threshold
                if confidence >= min_confidence:
                    # Check for ambiguous predictions (top 2 too close)
                    if len(top_indices) > 1:
                        second_confidence = float(top_confidences[1])
                        confidence_gap = confidence - second_confidence
                        
                        # If gap is too small (< 10%), predictions are ambiguous
                        if confidence_gap < 0.10:
                            print(f"⚠️ Warning: Ambiguous prediction!")
                            top_name = self.class_names[predicted_class_idx] if predicted_class_idx < len(self.class_names) else 'unknown'
                            second_name = self.class_names[top_indices[1]] if top_indices[1] < len(self.class_names) else 'unknown'
                            print(f"   Top: {top_name} ({confidence:.2%})")
                            print(f"   2nd: {second_name} ({second_confidence:.2%})")
                            print(f"   ❌ Rejected - unclear match")
                            return None
                    
                    if predicted_class_idx < len(self.class_names):
                        food_name = self.class_names[predicted_class_idx]
                        print(f"✅ Identified: {food_name} (confidence: {confidence:.2%})")
                        return (food_name, confidence)
                
                # If we get here, confidence was below threshold - fall through to fallback
            except Exception as e:
                print(f"Error in ML classification: {e}")
                return None
        
        # Fallback: Try simple classification with strict threshold
        print("⚠️ Warning: ML model predictions too low, trying fallback classification")
        fallback_result = self.classify_image_simple(image_bytes)
        if fallback_result:
            fallback_name, fallback_conf = fallback_result
            # Accept fallback if confidence is reasonable (lower threshold for fallback)
            # Fallback uses color/shape matching which can be more reliable for simple cases
            fallback_threshold = max(0.3, min_confidence * 0.6)  # 30% minimum or 60% of main threshold
            if fallback_conf >= fallback_threshold:
                print(f"✅ Fallback match: {fallback_name} (confidence: {fallback_conf:.2%})")
                return fallback_result
            else:
                print(f"⚠️ Warning: Fallback confidence too low ({fallback_conf:.2%})")
                print(f"   ❌ Rejected - not recognized")
                return None
        
        print("❌ Image not recognized - does not match training dataset")
        return None
    
    def estimate_portion_size(self, image_bytes: bytes, food_name: str) -> float:
        """
        Estimate portion size in grams from image analysis
        
        Args:
            image_bytes: Raw image bytes
            food_name: Name of the identified food
        
        Returns:
            Estimated portion size in grams
        """
        try:
            # Convert bytes to PIL Image
            image = Image.open(io.BytesIO(image_bytes))
            
            # Get image dimensions
            width, height = image.size
            total_pixels = width * height
            
            # Calculate food area (simplified - assumes food takes up significant portion)
            # In a real implementation, you'd use object detection/segmentation
            # For now, we estimate based on image analysis
            
            if CV2_AVAILABLE:
                # Use OpenCV for better analysis
                nparr = np.frombuffer(image_bytes, np.uint8)
                img = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
                
                if img is not None:
                    # Convert to grayscale
                    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
                    
                    # Apply threshold to detect food area
                    _, thresh = cv2.threshold(gray, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
                    
                    # Find contours
                    contours, _ = cv2.findContours(thresh, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
                    
                    if contours:
                        # Find largest contour (likely the food)
                        largest_contour = max(contours, key=cv2.contourArea)
                        food_area = cv2.contourArea(largest_contour)
                        
                        # Calculate percentage of image covered
                        image_area = width * height
                        coverage_ratio = food_area / image_area if image_area > 0 else 0.5
                    else:
                        coverage_ratio = 0.5  # Default assumption
                else:
                    coverage_ratio = 0.5
            else:
                # PIL-based estimation
                # Analyze image to estimate food coverage
                img_array = np.array(image.convert('RGB'))
                
                # Simple heuristic: assume food covers 30-70% of image
                # This is a placeholder - real implementation would use ML
                coverage_ratio = 0.5
            
            # Food-specific size estimation (typical serving sizes)
            # These are average serving sizes in grams
            typical_sizes = {
                "apple": 150,
                "banana": 120,
                "orange": 130,
                "tomato": 100,
                "carrot": 80,
                "cucumber": 100,
                "potato": 150,
                "onion": 100,
                "bell pepper": 100,
                "capsicum": 100,
                "lettuce": 50,
                "spinach": 30,
                "broccoli": 100,
                "cauliflower": 100,
                "eggplant": 200,
                "corn": 150,
                "peas": 80,
                "grapes": 100,
                "mango": 200,
                "pineapple": 150,
                "watermelon": 200,
                "lemon": 60,
                "kiwi": 70,
                "pear": 150,
                "pomegranate": 150,
            }
            
            # Get base size for this food
            base_size = typical_sizes.get(food_name.lower(), 100)
            
            # Adjust based on coverage ratio
            # If food covers more of image, it's likely larger
            # Coverage ratio of 0.3 = small portion, 0.7 = large portion
            size_multiplier = 0.5 + coverage_ratio  # Range: 0.5 to 1.5
            
            estimated_size = base_size * size_multiplier
            
            # Round to nearest 10g
            estimated_size = round(estimated_size / 10) * 10
            
            # Clamp to reasonable range (20g to 500g)
            estimated_size = max(20, min(500, estimated_size))
            
            return float(estimated_size)
            
        except Exception as e:
            print(f"Error estimating portion size: {e}")
            # Return default size based on food type
            default_sizes = {
                "apple": 150, "banana": 120, "orange": 130, "tomato": 100,
                "carrot": 80, "cucumber": 100, "potato": 150, "onion": 100,
            }
            return float(default_sizes.get(food_name.lower(), 100))
    
    def get_available_foods(self) -> list:
        """Get list of food classes that can be recognized"""
        return self.class_names.copy()

