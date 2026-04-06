import os
import time
from ultralytics import YOLO

import torchvision.transforms.functional as TF

def custom_normalize(trainer):
    """
    Custom Preprocessing Step:
    Applies strict TensorFlow-derived Mean shift prior to the backbone.
    Standard YOLO rescaling handles 0-1, so we natively inject the shift here.
    """
    mean = [0.470, 0.456, 0.438]
    std = [1.0, 1.0, 1.0] # Zero-centered shift only as requested
    
    if hasattr(trainer, 'batch') and 'img' in trainer.batch:
        trainer.batch['img'] = TF.normalize(trainer.batch['img'], mean=mean, std=std)

def train_model():
    """
    Core Training Loop for YOLOv8-seg on the Oasis Desert Dataset.
    Optimized for highly generalized performance.
    """
    
    # 1. Initialize Transfer Learning
    print("Initializing YOLOv8 Nano Segmentation Model...")
    model = YOLO("yolov8n-seg.pt")
    
    # Bind the intercept callback
    model.add_callback("on_train_batch_start", custom_normalize)

    
    # Get the project root folder
    base_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
    yaml_path = os.path.join(base_dir, "oasis_desert.yaml")
    
    # 2. Hyperparameters & Training Execution
    print("\nStarting the training process...")
    
    try:
        results = model.train(
            data=yaml_path,
            epochs=100,            
            imgsz=256,
            batch=16,
            lr0=0.001,             # Conservative LR for transfer learning
            
            # Native YOLO Augmentations
            hsv_h=0.015,           
            hsv_s=0.7,             
            hsv_v=0.4,             
            fliplr=0.5,            
            
            # Valid Class Imbalance Strategy
            # Due to the deprecation of direct Focal Loss kwargs (fl_gamma), we rely on
            # aggressively boosting the classification loss (cls). This increases the mathematical
            # penalty for misclassifying difficult minor classes like 'Log' or 'Ground Clutter'.
            cls=3.0,
            
            project="offroad_segmentation",
            name="desert_run_1",
            device=0             # Use GPU (0) if available, else 'cpu'
        )
    except RuntimeError as e:
        print("CUDA Error detected. Your Python 3.14 environment might not have the correct PyTorch GPU wheels. Fallback: change device='0' to device='cpu' to test, or downgrade to Python 3.11.")
        # Alternatively, handle or exit
        return None
    
    return model

def evaluate_inference_speed(model):
    """
    Runs evaluation on a sample test image to benchmark the inference speed.
    """
    if model is None:
        print("Skipping evaluation due to model training failure.")
        return

    print("\n--- Running Inference Speed Benchmark ---")
    
    base_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
    
    # Adjust path if testing_desert is located differently
    test_image_dir = os.path.join(base_dir, "testing_desert", "Offroad_Segmentation_testImages", "Color_Images")
    
    if not os.path.exists(test_image_dir):
        print(f"Warning: Test directory not found at {test_image_dir}. Skipping speed test.")
        return
        
    test_images = [f for f in os.listdir(test_image_dir) if f.endswith(('.jpg', '.png', '.jpeg'))]
    
    if not test_images:
        print("No sample images found in the test directory. Skipping speed test.")
        return
        
    sample_img_path = os.path.join(test_image_dir, test_images[0])
    print(f"Testing inference on: {sample_img_path}")
    
    # Warm-up run
    _ = model(sample_img_path, verbose=False)
    
    # Timed inference run
    start_time = time.time()
    results = model(sample_img_path, imgsz=640, verbose=False)
    end_time = time.time()
    
    inference_time_ms = (end_time - start_time) * 1000
    print("\nRESULTS:")
    print(f"Total Inference Time: {inference_time_ms:.2f} ms")

if __name__ == "__main__":
    trained_model = train_model()
    evaluate_inference_speed(trained_model)
