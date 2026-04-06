import os
import time
import glob
import requests
from ultralytics import YOLO

# Target backend API
API_URL = "http://127.0.0.1:8000/api/telemetry"

def get_latest_weights():
    """Scans the offroad_segmentation directory for the latest best.pt weights."""
    base_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
    runs_dir = os.path.join(base_dir, "offroad_segmentation")
    
    if not os.path.exists(runs_dir):
        return None
        
    subdirs = [os.path.join(runs_dir, d) for d in os.listdir(runs_dir) if os.path.isdir(os.path.join(runs_dir, d))]
    if not subdirs:
        return None
        
    latest_run = max(subdirs, key=os.path.getmtime)
    weights_path = os.path.join(latest_run, "weights", "best.pt")
    
    if os.path.exists(weights_path):
        return weights_path
    return None

def start_telemetry_bridge():
    """
    Simulates a UGV real-time camera feed.
    Pushes detected critical obstacles directly to the dashboard.
    """
    print("Initializing Oasis.AI Telemetry Bridge...")
    
    weights_path = get_latest_weights()
    if not weights_path:
        print("[CRITICAL ERROR] Could not find YOLO weights. Have you completed a training run?")
        return
        
    try:
        model = YOLO(weights_path)
    except Exception as e:
        print(f"Failed to load model from {weights_path}: {e}")
        return

    base_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
    test_image_dir = os.path.join(base_dir, "testing_desert", "Offroad_Segmentation_testImages", "Color_Images")
    
    if not os.path.exists(test_image_dir):
        print(f"[CRITICAL ERROR] Test image directory not found: {test_image_dir}")
        return
        
    images = glob.glob(os.path.join(test_image_dir, "*.*"))
    if not images:
        print(f"[WARNING] No test images found in {test_image_dir}")
        return

    print(f"\nModel Loaded: {weights_path}")
    print(f"Connecting to Dashboard: {API_URL}")
    print("Initiating Camera Feed Simulation loop...\n")

    # Define critical classes we care about stopping the UGV for
    critical_keywords = ["Rock", "Log", "Bush"]

    # Continuous stream loop
    while True:
        for img_path in images:
            # Measure strictly inference time
            start_time = time.time()
            results = model(img_path, verbose=False, imgsz=256)
            inference_time = (time.time() - start_time) * 1000

            target_detected = None
            target_conf = 0.0

            # Parse results
            result = results[0]
            names = result.names
            
            if result.boxes:
                for box in result.boxes:
                    cls_idx = int(box.cls[0].item())
                    conf = float(box.conf[0].item())
                    cls_name = names[cls_idx]
                    
                    # Logic block checking for our specific hazard targets
                    if any(keyword in cls_name for keyword in critical_keywords) and conf > 0.5:
                        target_detected = cls_name
                        target_conf = conf
                        break # Send the first critical alert found in the frame

            # Prepare telemetry payload
            payload = {
                "object_detected": target_detected if target_detected else "",
                "confidence": target_conf,
                "inference_time": inference_time
            }
            
            # Send to FastAPI Dashboard via long polling / REST POST
            if target_detected:
                try:
                    res = requests.post(API_URL, json=payload, timeout=2)
                    if res.status_code == 200:
                        print(f"[SUCCESS] Alert pushed -> {target_detected} ({target_conf:.2f})")
                except requests.exceptions.RequestException:
                    print("Dashboard Offline - Logging detections locally.")
            else:
                 # Send generic telemetry (speed only) to keep dashboard numbers active
                 try:
                    requests.post(API_URL, json=payload, timeout=2)
                 except requests.exceptions.RequestException:
                    pass

            # Simulate hardware shutter cycle (Wait 1 second before next frame)
            time.sleep(1)

if __name__ == "__main__":
    start_telemetry_bridge()
