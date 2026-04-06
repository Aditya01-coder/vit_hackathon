import os
import time
from ultralytics import YOLO

def test_model():
    """
    Official Evaluation Engine for Oasis.AI
    Calculates final validation metrics and benchmarks inference speeds against
    the hold-out test set for the hackathon deliverables.
    """
    # Define exact path to weights 
    base_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
    weights_path = os.path.join(base_dir, "runs", "segment", "train", "weights", "best.pt")
    yaml_path = os.path.join(base_dir, "oasis_desert.yaml")
    
    # 1. Model Loading & Verification
    print("Initializing Test Sequence...")
    if not os.path.exists(weights_path):
        print(f"\n[CRITICAL ERROR] Model weights not found at: {weights_path}")
        print("You must run train.py first to generate the compiled model!")
        return
        
    try:
        model = YOLO(weights_path)
        print("Successfully loaded trained weights.")
    except Exception as e:
        print(f"Failed to load weights. Error: {e}")
        return

    # 2. Validation Run (IoU calculation)
    print("\n--- Running Validation Sequence ---")
    # model.val() computes quantitative metrics (mAP, IoU, etc.)
    # We specify split='test' to tell Ultralytics to use the test dataset
    # specified in the yaml instead of the default val dataset.
    metrics = model.val(data=yaml_path, split="test", imgsz=256)
    
    print("\nValidation Complete. Metrics stored automatically.")
    
    # 3. Speed Benchmarking
    print("\n--- Executing Inference Speed Benchmark ---")
    # Predicting over the test set, forcing save=True to compile visual proof
    
    # Resolving path to the test images based on standard deployment
    # Please ensure valid paths matching your oasis_desert.yaml setup
    test_image_dir = os.path.join(base_dir, "testing_desert", "Offroad_Segmentation_testImages")
    
    if not os.path.exists(test_image_dir):
        print(f"Warning: Could not find raw test images at {test_image_dir} for standalone speed test.")
        # Fallback to model's built-in benchmarking on the test set if exact paths drift
        test_source = yaml_path
    else:
        test_source = test_image_dir
        
    # Start timed inference
    start_time = time.time()
    results = model.predict(source=test_source, save=True, imgsz=256, device="0")
    end_time = time.time()
    
    total_time_ms = (end_time - start_time) * 1000
    images_processed = len(results)
    
    if images_processed > 0:
        speed_per_image = total_time_ms / images_processed
        print(f"\nInference Speed Benchmark: {speed_per_image:.2f}ms per image")
        
        if speed_per_image < 50.0:
            print("STATUS: PASS (Meets < 50ms edge requirement)")
        else:
            print("STATUS: FAIL (Exceeded 50ms edge requirement - Optimization needed)")
    else:
        print("\nNo images processed. Please verify your test directory.")

if __name__ == "__main__":
    test_model()
