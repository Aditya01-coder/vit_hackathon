import shutil
from pathlib import Path

for split in ['train', 'val']:
    base = Path(fr"C:\projects\yolo\Offroad_Segmentation_Training_Dataset\Offroad_Segmentation_Training_Dataset\{split}")
    
    # Create standard images folder
    img_out = base / "images"
    img_out.mkdir(exist_ok=True)
    
    # Copy all images
    for f in (base / "Color_Images").glob("*.png"):
        shutil.copy2(f, img_out / f.name)
    
    print(f"{split}: copied {len(list(img_out.glob('*.png')))} images")