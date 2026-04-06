import argparse
from pathlib import Path
from typing import Dict, List, Tuple

import numpy as np
import yaml
try:
    from ultralytics import YOLO
except ImportError:
    YOLO = None

try:
    import cv2
except ImportError:
    cv2 = None


def project_root() -> Path:
    return Path(__file__).resolve().parent.parent


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Run YOLOv8-seg predictions and compute IoU + mAP metrics."
    )
    parser.add_argument(
        "--weights",
        type=str,
        default="",
        help="Path to trained YOLOv8-seg weights (optional).",
    )
    parser.add_argument(
        "--data",
        type=str,
        default=r"c:\projects\yolo\oasis_desert.yaml",
        help="Path to data yaml.",
    )
    parser.add_argument(
        "--split",
        type=str,
        default="val",
        choices=["train", "val", "test"],
        help="Dataset split for evaluation.",
    )
    parser.add_argument(
        "--source",
        type=str,
        default="",
        help="Source (image, folder, video) for prediction. Auto-detected if omitted.",
    )
    parser.add_argument(
        "--imgsz", type=int, default=640, help="Inference image size."
    )
    parser.add_argument(
        "--conf", type=float, default=0.25, help="Confidence threshold."
    )
    parser.add_argument(
        "--iou",
        type=float,
        default=0.7,
        help="NMS IoU threshold for prediction/validation.",
    )
    parser.add_argument(
        "--device",
        type=str,
        default="cpu",
        help='Device, e.g. "cpu", "0", "0,1".',
    )
    parser.add_argument(
        "--save-pred",
        action="store_true",
        help="Save prediction visualizations.",
    )
    parser.add_argument(
        "--no-save-pred",
        action="store_true",
        help="Disable saving prediction visualizations.",
    )
    parser.add_argument(
        "--show",
        action="store_true",
        help="Display prediction windows.",
    )
    parser.add_argument(
        "--no-show",
        action="store_true",
        help="Disable prediction windows.",
    )
    parser.add_argument(
        "--eval",
        action="store_true",
        help="Also run validation and IoU/mAP evaluation.",
    )
    parser.add_argument(
        "--project",
        type=str,
        default=r"c:\projects\yolo\runs\segment\Oasis_GPU_Run",
        help="Ultralytics output project directory.",
    )
    parser.add_argument(
        "--name",
        type=str,
        default="v1_640px14",
        help="Ultralytics output run name.",
    )
    return parser.parse_args()


def resolve_split_image_dir(data_yaml: Path, split: str) -> Tuple[Path, Path, Dict[int, str]]:
    with data_yaml.open("r", encoding="utf-8") as f:
        data_cfg = yaml.safe_load(f)

    base_path = Path(data_cfg["path"])
    split_rel = data_cfg[split]
    images_dir = (base_path / split_rel).resolve()
    labels_dir = Path(str(images_dir).replace("\\images", "\\labels").replace("/images", "/labels"))

    names_cfg = data_cfg.get("names", {})
    if isinstance(names_cfg, dict):
        class_names = {int(k): str(v) for k, v in names_cfg.items()}
    else:
        class_names = {i: str(v) for i, v in enumerate(names_cfg)}

    return images_dir, labels_dir, class_names


def read_label_polygons(label_path: Path) -> List[Tuple[int, np.ndarray]]:
    polys: List[Tuple[int, np.ndarray]] = []
    if not label_path.exists():
        return polys

    with label_path.open("r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            parts = line.split()
            if len(parts) < 7:
                continue
            cls_id = int(float(parts[0]))
            coords = np.array([float(x) for x in parts[1:]], dtype=np.float32)
            if coords.size % 2 != 0:
                continue
            polys.append((cls_id, coords.reshape(-1, 2)))
    return polys


def polygons_to_class_masks(
    polygons: List[Tuple[int, np.ndarray]], h: int, w: int, num_classes: int
) -> np.ndarray:
    if cv2 is None:
        raise ImportError("OpenCV is required for IoU evaluation. Install with: pip install opencv-python")
    gt = np.zeros((num_classes, h, w), dtype=np.uint8)
    for cls_id, poly_norm in polygons:
        if not (0 <= cls_id < num_classes):
            continue
        poly = np.copy(poly_norm)
        poly[:, 0] *= w
        poly[:, 1] *= h
        poly = np.round(poly).astype(np.int32)
        cv2.fillPoly(gt[cls_id], [poly], 1)
    return gt


def prediction_to_class_masks(result, num_classes: int, h: int, w: int) -> np.ndarray:
    if cv2 is None:
        raise ImportError("OpenCV is required for IoU evaluation. Install with: pip install opencv-python")
    pred = np.zeros((num_classes, h, w), dtype=np.uint8)
    if result.masks is None or result.boxes is None or len(result.boxes) == 0:
        return pred

    masks = result.masks.data.cpu().numpy()
    classes = result.boxes.cls.cpu().numpy().astype(int)

    for i in range(min(len(classes), masks.shape[0])):
        cls_id = classes[i]
        if not (0 <= cls_id < num_classes):
            continue
        mask_bin = (masks[i] > 0.5).astype(np.uint8)
        if mask_bin.shape != (h, w):
            mask_bin = cv2.resize(mask_bin, (w, h), interpolation=cv2.INTER_NEAREST)
        pred[cls_id] = np.maximum(pred[cls_id], mask_bin)
    return pred


def compute_miou(
    model,
    image_paths: List[Path],
    labels_dir: Path,
    num_classes: int,
    imgsz: int,
    conf: float,
    iou: float,
    device: str,
) -> Tuple[float, Dict[int, float], int]:
    intersections = np.zeros(num_classes, dtype=np.float64)
    unions = np.zeros(num_classes, dtype=np.float64)
    evaluated_images = 0

    for img_path in image_paths:
        results = model.predict(
            source=str(img_path),
            imgsz=imgsz,
            conf=conf,
            iou=iou,
            device=device,
            verbose=False,
            save=False,
        )
        if not results:
            continue
        result = results[0]
        h, w = result.orig_shape

        label_path = labels_dir / f"{img_path.stem}.txt"
        polygons = read_label_polygons(label_path)
        gt_masks = polygons_to_class_masks(polygons, h, w, num_classes)
        pred_masks = prediction_to_class_masks(result, num_classes, h, w)

        for c in range(num_classes):
            gt_c = gt_masks[c]
            pred_c = pred_masks[c]
            inter = np.logical_and(gt_c, pred_c).sum()
            union = np.logical_or(gt_c, pred_c).sum()
            intersections[c] += inter
            unions[c] += union

        evaluated_images += 1

    class_ious: Dict[int, float] = {}
    valid_ious: List[float] = []
    for c in range(num_classes):
        if unions[c] > 0:
            iou_c = float(intersections[c] / unions[c])
            class_ious[c] = iou_c
            valid_ious.append(iou_c)

    miou = float(np.mean(valid_ious)) if valid_ious else 0.0
    return miou, class_ious, evaluated_images


def print_map_metrics(metrics) -> None:
    print("\n=== mAP Metrics (from Ultralytics val) ===")
    seg = getattr(metrics, "seg", None)
    if seg is not None:
        map50 = getattr(seg, "map50", None)
        map5095 = getattr(seg, "map", None)
        print(f"Seg mAP@50: {map50 if map50 is not None else 'N/A'}")
        print(f"Seg mAP@50-95: {map5095 if map5095 is not None else 'N/A'}")
    else:
        print("Segmentation metrics not found in validation output.")


def resolve_existing_path(input_path: str, base_dir: Path) -> Path:
    candidate = Path(input_path)
    if candidate.exists():
        return candidate.resolve()
    if not candidate.is_absolute():
        alt = (base_dir / candidate).resolve()
        if alt.exists():
            return alt
    return candidate


def find_best_weights(base_dir: Path) -> Path | None:
    runs_segment = base_dir / "runs" / "segment"
    if not runs_segment.exists():
        return None
    candidates = sorted(
        runs_segment.rglob("weights/best.pt"),
        key=lambda p: p.stat().st_mtime,
        reverse=True,
    )
    return candidates[0].resolve() if candidates else None


def fallback_weights(base_dir: Path) -> Path | str:
    # Prefer local checkpoint if available.
    local_ckpt = (base_dir / "yolov8n-seg.pt").resolve()
    if local_ckpt.exists():
        return local_ckpt
    # Ultralytics can auto-download this named model.
    return "yolov8n-seg.pt"


def _has_media_files(path: Path) -> bool:
    if not path.exists():
        return False
    if path.is_file():
        return path.suffix.lower() in {
            ".jpg", ".jpeg", ".png", ".bmp", ".tif", ".tiff", ".webp",
            ".mp4", ".avi", ".mov", ".mkv", ".wmv", ".webm",
        }
    for p in path.iterdir():
        if p.is_file() and p.suffix.lower() in {
            ".jpg", ".jpeg", ".png", ".bmp", ".tif", ".tiff", ".webp",
            ".mp4", ".avi", ".mov", ".mkv", ".wmv", ".webm",
        }:
            return True
    return False


def resolve_source(args_source: str, base_dir: Path, data_yaml: Path | None, split: str) -> str:
    if args_source:
        return str(resolve_existing_path(args_source, base_dir))

    candidates: List[Path] = [
        (base_dir / "testing_desert" / "Offroad_Segmentation_testImages").resolve(),
        (base_dir / "Offroad_Segmentation_Training_Dataset" / "Offroad_Segmentation_Training_Dataset" / "val" / "images").resolve(),
        (base_dir / "Offroad_Segmentation_Training_Dataset" / "Offroad_Segmentation_Training_Dataset" / "val" / "Color_Images").resolve(),
        (base_dir / "Offroad_Segmentation_Training_Dataset" / "Offroad_Segmentation_Training_Dataset" / "train" / "images").resolve(),
        (base_dir / "Offroad_Segmentation_Training_Dataset" / "Offroad_Segmentation_Training_Dataset" / "train" / "Color_Images").resolve(),
    ]

    if data_yaml is not None and data_yaml.exists():
        try:
            images_dir, _, _ = resolve_split_image_dir(data_yaml, split)
            candidates.append(images_dir)
        except Exception:
            pass
        # Also try color image folders for split when labels are in Segmentation.
        data_root = data_yaml.parent
        candidates.extend(
            [
                (data_root / split / "Color_Images").resolve(),
                (data_root / split / "images").resolve(),
            ]
        )

    for c in candidates:
        if _has_media_files(c):
            return str(c)

    return str(base_dir)


def main() -> None:
    args = parse_args()
    if YOLO is None:
        print("Ultralytics is not installed in this Python environment.")
        print("Install it with: pip install ultralytics")
        return

    base_dir = project_root()
    weights = resolve_existing_path(args.weights, base_dir) if args.weights else Path("")
    data_yaml = resolve_existing_path(args.data, base_dir)

    if not args.weights or not weights.exists():
        auto_weights = find_best_weights(base_dir)
        if auto_weights is not None:
            if args.weights:
                print(f"Provided weights not found: {weights}")
            print(f"Using auto-detected latest weights: {auto_weights}")
            weights = auto_weights
        else:
            weights = fallback_weights(base_dir)
            print(f"No trained weights found. Falling back to: {weights}")

    model = YOLO(str(weights))

    save_pred = not args.no_save_pred
    show_pred = not args.no_show
    if args.save_pred:
        save_pred = True
    if args.show:
        show_pred = True

    source = resolve_source(args.source, base_dir, data_yaml if data_yaml.exists() else None, args.split)
    project_dir = resolve_existing_path(args.project, base_dir)
    run_name = args.name

    print("\n=== Running Predictions ===")
    print(f"Source: {source}")
    print(f"Save predictions: {save_pred}")
    print(f"Show predictions: {show_pred}")
    print(f"Saving to: {project_dir / run_name}")
    try:
        pred_results = model.predict(
            source=source,
            imgsz=args.imgsz,
            conf=args.conf,
            iou=args.iou,
            device=args.device,
            save=save_pred,
            show=show_pred,
            project=str(project_dir),
            name=run_name,
            exist_ok=True,
            verbose=False,
        )
    except Exception as exc:
        if show_pred:
            print(f"Display failed ({exc}). Retrying with --no-show...")
            pred_results = model.predict(
                source=source,
                imgsz=args.imgsz,
                conf=args.conf,
                iou=args.iou,
                device=args.device,
                save=save_pred,
                show=False,
                project=str(project_dir),
                name=run_name,
                exist_ok=True,
                verbose=False,
            )
        else:
            raise
    print(f"Predictions completed on {len(pred_results)} input(s).")
    if save_pred:
        print(f"Prediction images/masks saved to: {project_dir / run_name}")

    if not args.eval:
        return

    if not data_yaml.exists():
        print(f"Skipping evaluation: data yaml not found: {data_yaml}")
        return
    if cv2 is None:
        print("Skipping IoU evaluation: OpenCV (cv2) not installed.")
        return

    print("\n=== Running Validation (mAP) ===")
    metrics = model.val(
        data=str(data_yaml),
        split=args.split,
        imgsz=args.imgsz,
        conf=args.conf,
        iou=args.iou,
        device=args.device,
        verbose=False,
    )
    print_map_metrics(metrics)

    images_dir, labels_dir, class_names = resolve_split_image_dir(data_yaml, args.split)
    if not images_dir.exists():
        raise FileNotFoundError(f"Image split directory not found: {images_dir}")

    image_paths = sorted(
        [p for p in images_dir.iterdir() if p.suffix.lower() in {".jpg", ".jpeg", ".png", ".bmp"}]
    )
    if not image_paths:
        raise RuntimeError(f"No images found in split directory: {images_dir}")

    print("\n=== Computing Semantic IoU / mIoU ===")
    num_classes = len(class_names)
    miou, class_ious, n_eval = compute_miou(
        model=model,
        image_paths=image_paths,
        labels_dir=labels_dir,
        num_classes=num_classes,
        imgsz=args.imgsz,
        conf=args.conf,
        iou=args.iou,
        device=args.device,
    )

    print(f"Evaluated images: {n_eval}")
    print(f"Mean IoU (mIoU): {miou:.4f}")
    print("Class IoU:")
    for cls_id in sorted(class_names):
        name = class_names[cls_id]
        val = class_ious.get(cls_id, None)
        if val is None:
            print(f"  {cls_id:2d} ({name}): N/A (no GT or predictions in union)")
        else:
            print(f"  {cls_id:2d} ({name}): {val:.4f}")


if __name__ == "__main__":
    main()
