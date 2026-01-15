"""
Advanced Training Script for Food Image Classifier
Uses Transfer Learning with MobileNetV2/EfficientNet for maximum accuracy
"""
import os
import numpy as np
from pathlib import Path
import tensorflow as tf
from tensorflow import keras
from tensorflow.keras import layers, models
from tensorflow.keras.applications import MobileNetV2, EfficientNetB0, ResNet50V2
from tensorflow.keras.preprocessing.image import ImageDataGenerator
from sklearn.model_selection import train_test_split
from sklearn.metrics import classification_report, confusion_matrix
from PIL import Image
import io
import json
from datetime import datetime

# Set random seeds for reproducibility
np.random.seed(42)
tf.random.set_seed(42)

# Enable mixed precision for faster training
tf.keras.mixed_precision.set_global_policy('mixed_float16')

def load_dataset(dataset_path: Path, img_size=(224, 224)):
    """
    Load images from dataset directory with enhanced preprocessing
    
    Args:
        dataset_path: Path to image_dateset directory
        img_size: Target image size (width, height)
    
    Returns:
        X: Image arrays, y: Class labels, class_names: List of class names
    """
    X = []
    y = []
    class_names = []
    
    # Get all class directories
    class_dirs = sorted([d for d in dataset_path.iterdir() 
                        if d.is_dir() and not d.name.startswith('.')])
    
    print(f"Found {len(class_dirs)} food classes")
    
    for class_idx, class_dir in enumerate(class_dirs):
        class_name = class_dir.name
        class_names.append(class_name)
        
        print(f"Loading {class_name}...", end=" ")
        
        # Get all image files
        image_files = list(class_dir.glob("*.jpg")) + \
                     list(class_dir.glob("*.JPG")) + \
                     list(class_dir.glob("*.jpeg")) + \
                     list(class_dir.glob("*.JPEG")) + \
                     list(class_dir.glob("*.png")) + \
                     list(class_dir.glob("*.PNG"))
        
        loaded_count = 0
        for img_file in image_files:
            try:
                # Load and preprocess image
                img = Image.open(img_file)
                
                # Convert to RGB if needed
                if img.mode != 'RGB':
                    img = img.convert('RGB')
                
                # Resize with high-quality resampling
                img = img.resize(img_size, Image.Resampling.LANCZOS)
                
                # Convert to array and normalize
                img_array = np.array(img).astype('float32') / 255.0
                
                # Ensure proper shape
                if img_array.shape == (*img_size, 3):
                    X.append(img_array)
                    y.append(class_idx)
                    loaded_count += 1
                
            except Exception as e:
                print(f"\nWarning: Could not load {img_file}: {e}")
                continue
        
        print(f"{loaded_count} images loaded")
    
    if len(X) == 0:
        raise ValueError("No images loaded from dataset!")
    
    X = np.array(X)
    y = np.array(y)
    
    print(f"\nTotal: {len(X)} images, {len(class_names)} classes")
    print(f"Image shape: {X.shape}")
    print(f"Class distribution:")
    unique, counts = np.unique(y, return_counts=True)
    for cls_idx, count in zip(unique, counts):
        print(f"  {class_names[cls_idx]}: {count} images")
    
    return X, y, class_names


def create_transfer_learning_model(num_classes: int, img_size=(224, 224), base_model_name='mobilenetv2'):
    """
    Create a transfer learning model using pre-trained weights
    
    Args:
        num_classes: Number of food classes
        img_size: Input image size
        base_model_name: 'mobilenetv2', 'efficientnet', or 'resnet50'
    
    Returns:
        Compiled Keras model
    """
    # Input layer
    inputs = keras.Input(shape=(*img_size, 3))
    
    # Choose base model
    if base_model_name == 'mobilenetv2':
        base_model = MobileNetV2(
            input_shape=(*img_size, 3),
            include_top=False,
            weights='imagenet',
            alpha=1.0
        )
        base_model.trainable = False  # Freeze base model initially
    elif base_model_name == 'efficientnet':
        base_model = EfficientNetB0(
            input_shape=(*img_size, 3),
            include_top=False,
            weights='imagenet'
        )
        base_model.trainable = False
    elif base_model_name == 'resnet50':
        base_model = ResNet50V2(
            input_shape=(*img_size, 3),
            include_top=False,
            weights='imagenet'
        )
        base_model.trainable = False
    else:
        raise ValueError(f"Unknown base model: {base_model_name}")
    
    # Build model
    x = base_model(inputs, training=False)
    
    # Global Average Pooling
    x = layers.GlobalAveragePooling2D()(x)
    
    # Add dense layers with regularization
    x = layers.Dense(512, activation='relu')(x)
    x = layers.BatchNormalization()(x)
    x = layers.Dropout(0.5)(x)
    
    x = layers.Dense(256, activation='relu')(x)
    x = layers.BatchNormalization()(x)
    x = layers.Dropout(0.4)(x)
    
    x = layers.Dense(128, activation='relu')(x)
    x = layers.Dropout(0.3)(x)
    
    # Output layer
    outputs = layers.Dense(num_classes, activation='softmax', dtype='float32')(x)
    
    model = keras.Model(inputs, outputs)
    
    # Compile model
    model.compile(
        optimizer=keras.optimizers.Adam(learning_rate=0.001),
        loss='sparse_categorical_crossentropy',
        metrics=['accuracy']
    )
    
    return model, base_model


def create_advanced_augmentation():
    """Create advanced data augmentation generator"""
    return ImageDataGenerator(
        rotation_range=30,           # Increased rotation
        width_shift_range=0.3,       # Increased shift
        height_shift_range=0.3,
        shear_range=0.2,             # Shear transformation
        zoom_range=0.3,              # Increased zoom
        horizontal_flip=True,
        vertical_flip=False,
        fill_mode='nearest',
        brightness_range=[0.7, 1.3], # Brightness variation
        channel_shift_range=0.2,     # Color channel shifts
        validation_split=0.0
    )


def train_model():
    """Main training function with advanced techniques"""
    # Paths
    backend_dir = Path(__file__).parent
    dataset_path = backend_dir / "image_dateset"
    models_dir = backend_dir / "models"
    
    # Create models directory if it doesn't exist
    models_dir.mkdir(exist_ok=True)
    
    if not dataset_path.exists():
        print(f"Error: Dataset directory not found at {dataset_path}")
        return
    
    print("=" * 70)
    print("ADVANCED Food Image Classifier Training")
    print("Using Transfer Learning for Maximum Accuracy")
    print("=" * 70)
    
    # Load dataset
    print("\n1. Loading dataset with enhanced preprocessing...")
    X, y, class_names = load_dataset(dataset_path, img_size=(224, 224))
    
    if len(X) == 0:
        print("Error: No images found in dataset!")
        return
    
    # Split dataset (80% train, 20% test)
    print("\n2. Splitting dataset...")
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42, stratify=y
    )
    
    # Further split training into train and validation (80% train, 20% val)
    X_train, X_val, y_train, y_val = train_test_split(
        X_train, y_train, test_size=0.2, random_state=42, stratify=y_train
    )
    
    print(f"Training samples: {len(X_train)}")
    print(f"Validation samples: {len(X_val)}")
    print(f"Test samples: {len(X_test)}")
    
    # Advanced data augmentation
    print("\n3. Setting up advanced data augmentation...")
    train_datagen = create_advanced_augmentation()
    val_datagen = ImageDataGenerator(rescale=1.0/255.0)  # Only rescale for validation
    
    # Create data generators
    train_generator = train_datagen.flow(
        X_train, y_train,
        batch_size=32,
        shuffle=True
    )
    
    val_generator = val_datagen.flow(
        X_val, y_val,
        batch_size=32,
        shuffle=False
    )
    
    # Create model with transfer learning
    print("\n4. Creating transfer learning model (MobileNetV2)...")
    model, base_model = create_transfer_learning_model(
        len(class_names),
        img_size=(224, 224),
        base_model_name='mobilenetv2'
    )
    
    print("\nModel Architecture:")
    model.summary()
    
    # Callbacks for better training
    callbacks = [
        keras.callbacks.EarlyStopping(
            monitor='val_accuracy',
            patience=15,
            restore_best_weights=True,
            verbose=1,
            mode='max'
        ),
        keras.callbacks.ReduceLROnPlateau(
            monitor='val_loss',
            factor=0.3,
            patience=7,
            min_lr=0.000001,
            verbose=1
        ),
        keras.callbacks.ModelCheckpoint(
            str(models_dir / "food_classifier_best.h5"),
            monitor='val_accuracy',
            save_best_only=True,
            verbose=1,
            mode='max'
        ),
        keras.callbacks.ModelCheckpoint(
            str(models_dir / "food_classifier_checkpoint.h5"),
            monitor='val_loss',
            save_best_only=True,
            verbose=1,
            mode='min'
        ),
        keras.callbacks.CSVLogger(
            str(models_dir / "training_log.csv"),
            append=False
        )
    ]
    
    # Phase 1: Train with frozen base model
    print("\n" + "=" * 70)
    print("PHASE 1: Training with frozen base model...")
    print("=" * 70)
    
    history1 = model.fit(
        train_generator,
        steps_per_epoch=max(1, len(X_train) // 32),
        epochs=50,
        validation_data=val_generator,
        validation_steps=max(1, len(X_val) // 32),
        callbacks=callbacks,
        verbose=1
    )
    
    # Phase 2: Fine-tune with unfrozen layers
    print("\n" + "=" * 70)
    print("PHASE 2: Fine-tuning (unfreezing top layers)...")
    print("=" * 70)
    
    # Unfreeze top layers of base model
    base_model.trainable = True
    # Freeze bottom layers, unfreeze top layers
    for layer in base_model.layers[:-30]:
        layer.trainable = False
    
    # Recompile with lower learning rate
    model.compile(
        optimizer=keras.optimizers.Adam(learning_rate=0.0001),  # Lower LR for fine-tuning
        loss='sparse_categorical_crossentropy',
        metrics=['accuracy']
    )
    
    # Fine-tune
    history2 = model.fit(
        train_generator,
        steps_per_epoch=max(1, len(X_train) // 32),
        epochs=30,
        validation_data=val_generator,
        validation_steps=max(1, len(X_val) // 32),
        callbacks=callbacks,
        verbose=1
    )
    
    # Combine histories
    combined_history = {
        'accuracy': history1.history['accuracy'] + history2.history['accuracy'],
        'val_accuracy': history1.history['val_accuracy'] + history2.history['val_accuracy'],
        'loss': history1.history['loss'] + history2.history['loss'],
        'val_loss': history1.history['val_loss'] + history2.history['val_loss'],
    }
    
    # Evaluate on test set
    print("\n" + "=" * 70)
    print("6. Evaluating on test set...")
    print("=" * 70)
    
    # Prepare test data
    X_test_normalized = X_test / 255.0
    
    test_loss, test_accuracy = model.evaluate(
        X_test_normalized, y_test, verbose=1
    )
    
    # Calculate top-3 accuracy manually
    y_pred_proba = model.predict(X_test_normalized, verbose=0)
    top3_correct = 0
    for i in range(len(y_test)):
        top3_preds = np.argsort(y_pred_proba[i])[-3:][::-1]
        if y_test[i] in top3_preds:
            top3_correct += 1
    test_top3 = top3_correct / len(y_test)
    
    print(f"\nTest Results:")
    print(f"  Test Accuracy: {test_accuracy:.4f} ({test_accuracy*100:.2f}%)")
    print(f"  Test Top-3 Accuracy: {test_top3:.4f} ({test_top3*100:.2f}%)")
    print(f"  Test Loss: {test_loss:.4f}")
    
    # Detailed classification report
    print("\n" + "=" * 70)
    print("Detailed Classification Report:")
    print("=" * 70)
    
    y_pred = model.predict(X_test_normalized, verbose=0)
    y_pred_classes = np.argmax(y_pred, axis=1)
    
    print("\nClassification Report:")
    print(classification_report(y_test, y_pred_classes, target_names=class_names))
    
    # Confusion matrix
    cm = confusion_matrix(y_test, y_pred_classes)
    print("\nConfusion Matrix:")
    print(cm)
    
    # Find misclassified samples
    misclassified = np.where(y_test != y_pred_classes)[0]
    if len(misclassified) > 0:
        print(f"\nMisclassified samples: {len(misclassified)}/{len(y_test)}")
        print("Top misclassifications:")
        for idx in misclassified[:10]:
            true_class = class_names[y_test[idx]]
            pred_class = class_names[y_pred_classes[idx]]
            confidence = y_pred[idx][y_pred_classes[idx]]
            print(f"  True: {true_class:20s} | Predicted: {pred_class:20s} | Confidence: {confidence:.2f}")
    
    # Save final model
    model_path = models_dir / "food_classifier.h5"
    model.save(str(model_path))
    print(f"\n7. Final model saved to {model_path}")
    
    # Save class names
    class_names_path = models_dir / "class_names.json"
    with open(class_names_path, 'w') as f:
        json.dump(class_names, f, indent=2)
    print(f"Class names saved to {class_names_path}")
    
    # Save training summary
    summary = {
        'timestamp': datetime.now().isoformat(),
        'test_accuracy': float(test_accuracy),
        'test_top3_accuracy': float(test_top3),
        'test_loss': float(test_loss),
        'num_classes': len(class_names),
        'num_training_samples': int(len(X_train)),
        'num_validation_samples': int(len(X_val)),
        'num_test_samples': int(len(X_test)),
        'model_type': 'MobileNetV2 Transfer Learning',
        'best_val_accuracy': float(max(combined_history['val_accuracy'])),
    }
    
    summary_path = models_dir / "training_summary.json"
    with open(summary_path, 'w') as f:
        json.dump(summary, f, indent=2)
    print(f"Training summary saved to {summary_path}")
    
    print("\n" + "=" * 70)
    print("Training completed successfully!")
    print("=" * 70)
    print(f"\nFinal Results:")
    print(f"  Best Validation Accuracy: {max(combined_history['val_accuracy']):.4f} ({max(combined_history['val_accuracy'])*100:.2f}%)")
    print(f"  Test Accuracy: {test_accuracy:.4f} ({test_accuracy*100:.2f}%)")
    print(f"  Test Top-3 Accuracy: {test_top3:.4f} ({test_top3*100:.2f}%)")
    
    if test_accuracy >= 0.95:
        print("\n🎉 Excellent! Model achieved >95% accuracy!")
    elif test_accuracy >= 0.90:
        print("\n✅ Great! Model achieved >90% accuracy!")
    elif test_accuracy >= 0.85:
        print("\n👍 Good! Model achieved >85% accuracy!")
    else:
        print("\n⚠️  Consider adding more training images or training longer.")


if __name__ == "__main__":
    # Check if TensorFlow is available
    try:
        import tensorflow as tf
        print(f"TensorFlow version: {tf.__version__}")
        print(f"GPU Available: {tf.config.list_physical_devices('GPU')}")
    except ImportError:
        print("Error: TensorFlow is not installed!")
        print("Please install it with: pip install tensorflow")
        exit(1)
    
    train_model()

