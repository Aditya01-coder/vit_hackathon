import cv2
import numpy as np
from pathlib import Path

def mask_to_yolo(mask_path, output_path, img_w, img_h):
    mask = cv2.imread(str(mask_path), cv2.IMREAD_GRAYSCALE)
    lines = []

    for class_id in range(1, 10):
        match = (mask == class_id).astype(np.uint8)
        if match.sum() == 0:
            continue
        contours, _ = cv2.findContours(match, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        for contour in contours:
            if cv2.contourArea(contour) < 50:
                continue

            # Simplify contour — reduces hundreds of points to ~10-20
            epsilon = 0.005 * cv2.arcLength(contour, True)
            simplified = cv2.approxPolyDP(contour, epsilon, True)

            if len(simplified) < 3:  # need at least 3 points
                continue

            points = simplified.reshape(-1, 2)
            normalized = []
            for x, y in points:
                normalized.extend([x / img_w, y / img_h])
            coords = " ".join(f"{v:.6f}" for v in normalized)
            lines.append(f"{class_id - 1} {coords}")

    with open(output_path, 'w') as f:
        f.write("\n".join(lines))

# Convert both train and val
for split in ['train', 'val']:
    mask_dir = Path(fr"C:\projects\yolo\Offroad_Segmentation_Training_Dataset\Offroad_Segmentation_Training_Dataset\{split}\Segmentation")
    img_dir  = Path(fr"C:\projects\yolo\Offroad_Segmentation_Training_Dataset\Offroad_Segmentation_Training_Dataset\{split}\Color_Images")
    out_dir  = Path(fr"C:\projects\yolo\Offroad_Segmentation_Training_Dataset\Offroad_Segmentation_Training_Dataset\{split}\labels")
    out_dir.mkdir(exist_ok=True)

    mask_files = list(mask_dir.glob("*.png"))
    print(f"Converting {split}: {len(mask_files)} masks...")

    for i, mask_path in enumerate(mask_files):
        img_path = img_dir / mask_path.name
        if not img_path.exists():
            continue
        img = cv2.imread(str(img_path))
        h, w = img.shape[:2]
        out_path = out_dir / (mask_path.stem + ".txt")
        mask_to_yolo(mask_path, out_path, w, h)
        if i % 500 == 0:
            print(f"  {i}/{len(mask_files)}")

    print(f"{split} done!")