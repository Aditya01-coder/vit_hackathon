from pathlib import Path

label_dir = Path(r"C:\projects\yolo\Offroad_Segmentation_Training_Dataset\Offroad_Segmentation_Training_Dataset\train\labels")

# Check first label file
first_label = list(label_dir.glob("*.txt"))[0]
print("File:", first_label.name)
with open(first_label) as f:
    content = f.read()
print(content[:500])  # first 500 chars

img_dir = Path(r"C:\projects\yolo\Offroad_Segmentation_Training_Dataset\Offroad_Segmentation_Training_Dataset\train\Color_Images")

label_names = {f.stem for f in label_dir.glob("*.txt")}
img_names = {f.stem for f in img_dir.glob("*.png")}

print("Labels:", len(label_names))
print("Images:", len(img_names))
print("Matched:", len(label_names & img_names))
print("Unmatched labels:", len(label_names - img_names))