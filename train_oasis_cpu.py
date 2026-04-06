from ultralytics import YOLO

if __name__ == '__main__':
    model = YOLO('yolov8n-seg.pt')
    model.train(
        data=r'C:\projects\yolo\oasis_desert.yaml',
        epochs=25,
        imgsz=256,
        batch=6,
        device=0,
        workers=2,
        project='Oasis_GPU_Run',
        amp=True,
        name='v1_640px'
    )