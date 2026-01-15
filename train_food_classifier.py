"""
Training Script for Food Image Classifier
Trains a CNN model using the image dataset
"""
import os
import numpy as np
from pathlib import Path
import tensorflow as tf
from tensorflow import keras
from tensorflow.keras import layers, models
from tensorflow.keras.preprocessing.image import ImageDataGenerator
from sklearn.model_selection import train_test_split
from PIL import Image
import io

# Set random seeds for reproducibility
np.random.seed(42)
tf.random.set_seed(42)

def load_dataset(dataset_path: Path, img_size=(224, 224)):
    """
    Load images from dataset directory
    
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
                
                # Resize
                img = img.resize(img_size)
                
                # Convert to array and normalize
                img_array = np.array(img).astype('float32') / 255.0
                
                X.append(img_array)
                y.append(class_idx)
                loaded_count += 1
                
            except Exception as e:
                print(f"\nWarning: Could not load {img_file}: {e}")
                continue
        
        print(f"{loaded_count} images loaded")
    
    X = np.array(X)
    y = np.array(y)
    
    print(f"\nTotal: {len(X)} images, {len(class_names)} classes")
    print(f"Image shape: {X.shape}")
    
    return X, y, class_names


def create_model(num_classes: int, img_size=(224, 224)):
    """
    Create a CNN model for food classification
    
    Args:
        num_classes: Number of food classes
        img_size: Input image size
    
    Returns:
        Compiled Keras model
    """
    model = models.Sequential([
        # First convolutional block
        layers.Conv2D(32, (3, 3), activation='relu', input_shape=(*img_size, 3)),
        layers.MaxPooling2D(2, 2),
        layers.BatchNormalization(),
        
        # Second convolutional block
        layers.Conv2D(64, (3, 3), activation='relu'),
        layers.MaxPooling2D(2, 2),
        layers.BatchNormalization(),
        
        # Third convolutional block
        layers.Conv2D(128, (3, 3), activation='relu'),
        layers.MaxPooling2D(2, 2),
        layers.BatchNormalization(),
        
        # Fourth convolutional block
        layers.Conv2D(128, (3, 3), activation='relu'),
        layers.MaxPooling2D(2, 2),
        layers.BatchNormalization(),
        
        # Flatten and dense layers
        layers.Flatten(),
        layers.Dropout(0.5),
        layers.Dense(512, activation='relu'),
        layers.BatchNormalization(),
        layers.Dropout(0.5),
        layers.Dense(256, activation='relu'),
        layers.Dense(num_classes, activation='softmax')
    ])
    
    # Compile model
    model.compile(
        optimizer=keras.optimizers.Adam(learning_rate=0.001),
        loss='sparse_categorical_crossentropy',
        metrics=['accuracy']
    )
    
    return model


def train_model():
    """Main training function"""
    # Paths
    backend_dir = Path(__file__).parent
    dataset_path = backend_dir / "image_dateset"
    models_dir = backend_dir / "models"
    
    # Create models directory if it doesn't exist
    models_dir.mkdir(exist_ok=True)
    
    if not dataset_path.exists():
        print(f"Error: Dataset directory not found at {dataset_path}")
        return
    
    print("=" * 60)
    print("Food Image Classifier Training")
    print("=" * 60)
    
    # Load dataset
    print("\n1. Loading dataset...")
    X, y, class_names = load_dataset(dataset_path)
    
    if len(X) == 0:
        print("Error: No images found in dataset!")
        return
    
    # Split dataset
    print("\n2. Splitting dataset...")
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42, stratify=y
    )
    
    print(f"Training samples: {len(X_train)}")
    print(f"Test samples: {len(X_test)}")
    
    # Data augmentation
    print("\n3. Setting up data augmentation...")
    datagen = ImageDataGenerator(
        rotation_range=20,
        width_shift_range=0.2,
        height_shift_range=0.2,
        horizontal_flip=True,
        zoom_range=0.2,
        fill_mode='nearest'
    )
    
    # Create model
    print("\n4. Creating model...")
    model = create_model(len(class_names))
    model.summary()
    
    # Callbacks
    callbacks = [
        keras.callbacks.EarlyStopping(
            monitor='val_loss',
            patience=10,
            restore_best_weights=True
        ),
        keras.callbacks.ReduceLROnPlateau(
            monitor='val_loss',
            factor=0.5,
            patience=5,
            min_lr=0.00001
        ),
        keras.callbacks.ModelCheckpoint(
            str(models_dir / "food_classifier_best.h5"),
            monitor='val_accuracy',
            save_best_only=True,
            verbose=1
        )
    ]
    
    # Train model
    print("\n5. Training model...")
    print("This may take a while...")
    
    history = model.fit(
        datagen.flow(X_train, y_train, batch_size=32),
        steps_per_epoch=len(X_train) // 32,
        epochs=50,
        validation_data=(X_test, y_test),
        callbacks=callbacks,
        verbose=1
    )
    
    # Evaluate model
    print("\n6. Evaluating model...")
    test_loss, test_accuracy = model.evaluate(X_test, y_test, verbose=0)
    print(f"Test Accuracy: {test_accuracy:.4f} ({test_accuracy*100:.2f}%)")
    print(f"Test Loss: {test_loss:.4f}")
    
    # Save final model
    model_path = models_dir / "food_classifier.h5"
    model.save(str(model_path))
    print(f"\n7. Model saved to {model_path}")
    
    # Save class names
    import json
    class_names_path = models_dir / "class_names.json"
    with open(class_names_path, 'w') as f:
        json.dump(class_names, f, indent=2)
    print(f"Class names saved to {class_names_path}")
    
    print("\n" + "=" * 60)
    print("Training completed successfully!")
    print("=" * 60)
    
    # Print training history summary
    print("\nTraining History:")
    print(f"  Best validation accuracy: {max(history.history['val_accuracy']):.4f}")
    print(f"  Final training accuracy: {history.history['accuracy'][-1]:.4f}")
    print(f"  Final validation accuracy: {history.history['val_accuracy'][-1]:.4f}")


if __name__ == "__main__":
    # Check if TensorFlow is available
    try:
        import tensorflow as tf
        print(f"TensorFlow version: {tf.__version__}")
    except ImportError:
        print("Error: TensorFlow is not installed!")
        print("Please install it with: pip install tensorflow")
        exit(1)
    
    train_model()

