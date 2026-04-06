import os
import cv2
import argparse
import albumentations as A

# ==============================================================================
# 🛑 STOP AND READ THIS 🛑
# ==============================================================================
# In-Place Dataset Aggregation:
# Augmented files will be dropped directly back into these source folders 
# to artificially expand the original dataset cleanly for YOLO.
# ==============================================================================

train_images_dir = r'C:\projects\yolo\Offroad_Segmentation_Training_Dataset\Offroad_Segmentation_Training_Dataset\train\Color_Images' 
train_masks_dir = r'C:\projects\yolo\Offroad_Segmentation_Training_Dataset\Offroad_Segmentation_Training_Dataset\train\Segmentation'

def purge_augmentations():
    """Removes all files strictly containing the '_aug' suffix to reset dataset state."""
    count = 0
    for directory in [train_images_dir, train_masks_dir]:
        if not os.path.exists(directory):
            continue
        for f in os.listdir(directory):
            if '_aug' in f:
                os.remove(os.path.join(directory, f))
                count += 1
    print(f"[PURGE COMPLETE] Successfully removed {count} generated augmentation files.")

def augment_data():
    transform = A.Compose([
        A.ColorJitter(brightness=0.2, contrast=0.2, saturation=0.2, hue=0.1, p=0.5),
        A.CoarseDropout(
            num_holes_range=(1, 8), 
            hole_height_range=(10, 32), 
            hole_width_range=(10, 32), 
            fill_value=0, 
            p=0.5
        ),
        A.GaussNoise(var_range=(10.0, 50.0), mean=0, p=0.3)
    ])

    try:
        image_files = [f for f in os.listdir(train_images_dir) if f.endswith(('.png', '.jpg', '.jpeg'))]
    except FileNotFoundError:
        print("\n[CRITICAL ERROR] Dataset folder not found!")
        print(f"I tried to look for images in: '{train_images_dir}'")
        return

    # GUARDRAIL: Filter out anything already augmented 
    # ensuring we only process pure baseline images
    source_images = [f for f in image_files if '_aug' not in f]

    if not source_images:
        print(f"No baseline source images found in '{train_images_dir}' or dataset already augmented.")
        return

    print(f"Found {len(source_images)} baseline images. Generating unified augmented dataset...")

    for img_name in source_images:
        img_path = os.path.join(train_images_dir, img_name)
        mask_path = os.path.join(train_masks_dir, img_name)

        if not os.path.exists(mask_path):
            continue

        image = cv2.imread(img_path)
        mask = cv2.imread(mask_path, cv2.IMREAD_GRAYSCALE)

        if image is None or mask is None:
            continue

        augmented = transform(image=image, mask=mask)
        aug_img = augmented['image']
        aug_mask = augmented['mask']

        name, ext = os.path.splitext(img_name)
        new_name = f"{name}_aug{ext}"
        
        # Save straight back to source to effectively 'merge' data for YOLO
        cv2.imwrite(os.path.join(train_images_dir, new_name), aug_img)
        cv2.imwrite(os.path.join(train_masks_dir, new_name), aug_mask)

    print("Augmentation complete! Dataset unified in-place.")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Oasis.AI Data Augmentation")
    parser.add_argument('--purge', action='store_true', help="Safely removes all augmented files to reset the directory.")
    args = parser.parse_args()

    if args.purge:
        purge_augmentations()
    else:
        augment_data()
