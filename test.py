import cv2
import numpy as np
from pathlib import Path

def mask_to_yolo(mask_path, output_path, img_w, img_h):
    mask = cv2.imread(str(mask_path), cv2.IMREAD_GRAYSCALE)
    lines = []

    for class_id in range(10):  # 0-9 classes
        match = (mask == class_id).astype(np.uint8)
        if match.sum() == 0:
            continue
            
        contours, _ = cv2.findContours(match, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)

        for contour in contours:
            if cv2.contourArea(contour) < 50:  # skip tiny regions
                continue
            points = contour.reshape(-1, 2)
            normalized = []
            for x, y in points:
                normalized.extend([x / img_w, y / img_h])
            coords = " ".join(f"{v:.6f}" for v in normalized)
            lines.append(f"{class_id} {coords}")

    with open(output_path, 'w') as f:
        f.write("\n".join(lines))

# Paths
mask_dir = Path(r"C:\projects\yolo\Offroad_Segmentation_Training_Dataset\Offroad_Segmentation_Training_Dataset\train\Segmentation")
img_dir  = Path(r"C:\projects\yolo\Offroad_Segmentation_Training_Dataset\Offroad_Segmentation_Training_Dataset\train\Color_Images")
out_dir  = Path(r"C:\projects\yolo\Offroad_Segmentation_Training_Dataset\Offroad_Segmentation_Training_Dataset\train\labels")
out_dir.mkdir(exist_ok=True)

mask_files = list(mask_dir.glob("*.png"))
print(f"Found {len(mask_files)} masks, converting...")

for i, mask_path in enumerate(mask_files):
    img_path = img_dir / mask_path.name
    if not img_path.exists():
        continue
    img = cv2.imread(str(img_path))
    h, w = img.shape[:2]
    out_path = out_dir / (mask_path.stem + ".txt")
    mask_to_yolo(mask_path, out_path, w, h)
    if i % 500 == 0:
        print(f"Progress: {i}/{len(mask_files)}")

print("Conversion done!")
print(f"Labels saved to: {out_dir}")