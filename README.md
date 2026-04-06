# Oasis.AI — Offroad Segmentation with YOLOv8

A YOLOv8-based instance segmentation model trained to identify and segment offroad terrain features including trees, bushes, grass, rocks, and landscape elements.

---

## Project Structure

```
C:\projects\yolo\
├── train_oasis_cpu.py          # Training script
├── oasis_desert.yaml           # Dataset configuration
├── reconvert.py                # Mask to YOLO label converter
└── runs\
    └── segment\
        └── Oasis_GPU_Run\      # ALL PREDICTIONS & RESULTS HERE
            └── v1_640px\
                ├── weights\
                │   ├── best.pt # Best model weights
                │   └── last.pt # Last epoch weights
                ├── results.csv # Training metrics
                └── labels.jpg  # Label distribution
```

---

## Predictions & Results

> **All predictions, segmentation outputs, and training results are saved inside:**
>
> ```
> runs\segment\Oasis_GPU_Run\
> ```
>
> Each training run creates a new subfolder (`v1_640px`, `v1_640px2`, etc.) containing weights, metrics, and visualizations.

---

## Classes

| ID | Class |
|---|---|
| 0 | Trees |
| 1 | Lush Bushes |
| 2 | Dry Grass |
| 3 | Dry Bushes |
| 4 | Ground Clutter |
| 5 | Flowers |
| 6 | Logs |
| 7 | Rocks |
| 8 | Landscape |

---

## Setup

### Requirements
- Python 3.11
- CUDA 12.1+
- NVIDIA GPU (trained on NVIDIA T500 Laptop GPU)

### Install Dependencies

```cmd
python -m venv venv
venv\Scripts\activate
pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu121
pip install ultralytics albumentations opencv-python-headless
```

---

## Training

```cmd
python train_oasis_cpu.py
```

### Training Configuration

| Parameter | Value |
|---|---|
| Model | YOLOv8n-seg |
| Epochs | 50 |
| Image Size | 640 |
| Batch Size | 4 |
| Device | CUDA (NVIDIA T500) |
| AMP | Enabled |

---

## Inference

Run predictions on new images or video:

```python
from ultralytics import YOLO

model = YOLO(r'runs\segment\Oasis_GPU_Run\v1_640px\weights\best.pt')

results = model.predict(
    source='your_image_or_video.mp4',
    device=0,
    show=True,
    save=True,
    conf=0.5
)
```

Predictions will be saved to `runs\segment\predict\`.

---

## Label Conversion

Original masks are grayscale PNGs where each pixel value corresponds to a class index. The `reconvert.py` script converts these to YOLO polygon format:

```cmd
python reconvert.py
```

---

## Hardware

- **GPU:** NVIDIA T500 Laptop GPU
- **CUDA:** 12.1
- **PyTorch:** cu121 build
- **OS:** Windows 11

---

## Team

**Team Decoded**
- Aditya
- Abhishek Bijjargi
