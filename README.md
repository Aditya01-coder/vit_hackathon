# Oasis.AI - Autonomous Off-Road Navigation System

> **Robust, edge-optimized telemetry and semantic segmentation for Unmanned Ground Vehicles (UGVs) operating in volatile desert environments.**

---

## 🎯 The Objective
Oasis.AI provides a high-fidelity visual pipeline designed explicitly for edge-tier UGVs deployed in chaotic environments. By precisely segmenting 10 completely disparate terrain and obstacle classifications, the system grants navigation stacks the comprehensive spatial awareness required to avoid critical collisions while mapping pathing corridors efficiently.

## 🧠 Architecture
Our core computer vision stack relies heavily on a deeply fine-tuned **YOLOv8-seg** architecture. 

To ensure our system can functionally integrate on restrictive edge-tier hardware, the Nano (`n`) backbone was selected and violently cross-optimized. Through rigorous hyperparameter constraint and transfer learning execution, Oasis.AI operates reliably with an **inference speed of < 50ms** per frame, easily satisfying the strict reactive thresholds required for real-time UGV maneuvering.

## 🏜️ Domain Randomization & Training Strategy
To overcome the limitations of synthetic graphics training and heavily combat catastrophic overfitting:
- **Offline Augmentation Strategy**: Uses `albumentations` to heavily deploy domain randomization. This pipeline mathematically coerces the model to generalize against occlusion (`CoarseDropout`), sensory hardware failure (`GaussNoise`), and intense dynamic lighting shifts between dawn and dusk (`ColorJitter`).
- **Minority Class Boosting**: Leverages extreme mathematical penalties (`cls=3.0`) deployed aggressively onto standard cross-entropy loss tracking. This explicitly barricades the network from ignoring highly critical but structurally minimal classes (e.g., *Logs*, *Ground Clutter*) in favor of massive macro classes (e.g., *Landscape*, *Sky*).

## 🚀 Execution & Deployment

### 1. Augment the Dataset
Generate the robust domain-randomized variations of the dataset before training:
```bash
python scripts/augment.py
```

### 2. Execute Training Node
Run the core training loop to spin up the YOLO model and converge weights:
```bash
python scripts/train.py
```

### 3. Validation & Testing Benchmark
Execute the dedicated evaluation engine against the hold-out set to calculate validation IoU and verify that edge-timing limits are protected:
```bash
python scripts/test.py
```

### 4. Telemetry Dashboard MVP
Spin up the FastAPI lightweight frontend monitor to track live inference speeds and real-time active alert feeds:
```bash
python dashboard/main.py
```

---
*Built for the Autonomous Semantic Segmentation Hackathon.*
