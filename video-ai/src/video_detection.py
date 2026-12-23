
from pathlib import Path
import cv2
import torch
from ultralytics import YOLO

# Project directories
BASE_DIR = Path(__file__).resolve().parent.parent
INPUT_DIR = BASE_DIR / "input"
OUTPUT_DIR = BASE_DIR / "output"

INPUT_VIDEO = INPUT_DIR / "test_video.mp4"
OUTPUT_VIDEO = OUTPUT_DIR / "processed_video.mp4"

# COCO classes:
# 0 = person, 1 = bicycle, 2 = car
# 3 = motorcycle, 5 = bus, 7 = truck
TARGET_CLASSES = [0, 1, 2, 3, 5, 7]

def main():
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    if not INPUT_VIDEO.exists():
        raise FileNotFoundError(
            f"Video not found: {INPUT_VIDEO}"
        )

    if not torch.cuda.is_available():
        raise RuntimeError("CUDA GPU is not available.")

    print("Loading YOLOv8 Nano model...")
    model = YOLO("yolov8n.pt")

    print("Using GPU:", torch.cuda.get_device_name(0))

    cap = cv2.VideoCapture(str(INPUT_VIDEO))

    if not cap.isOpened():
        raise RuntimeError("Could not open input video.")

    fps = cap.get(cv2.CAP_PROP_FPS)
    width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))

    if width <= 0 or height <= 0:
        cap.release()
        raise RuntimeError("Invalid video dimensions.")

    if fps <= 0:
        fps = 25.0

    fourcc = cv2.VideoWriter_fourcc(*"mp4v")
    writer = cv2.VideoWriter(
        str(OUTPUT_VIDEO),
        fourcc,
        fps,
        (width, height)
    )

    if not writer.isOpened():
        cap.release()
        raise RuntimeError("Could not create output video.")

    frame_number = 0
    detection_counts = {}

    print(f"Input resolution: {width}x{height}")
    print(f"Video FPS: {fps:.2f}")
    print(f"Total frames: {total_frames}")
    print("Starting AI video processing...")

    try:
        while True:
            success, frame = cap.read()

            if not success:
                break

            results = model.predict(
                source=frame,
                classes=TARGET_CLASSES,
                conf=0.35,
                imgsz=640,
                device=0,
                verbose=False
            )

            result = results[0]

            # Draw bounding boxes and labels
            annotated_frame = result.plot()

            # Count detected object classes
            if result.boxes is not None:
                for class_id in result.boxes.cls.int().tolist():
                    class_name = model.names[class_id]
                    detection_counts[class_name] = (
                        detection_counts.get(class_name, 0) + 1
                    )

            writer.write(annotated_frame)
            frame_number += 1

            if frame_number % 30 == 0:
                print(
                    f"Processed {frame_number}/{total_frames} frames"
                )

    finally:
        cap.release()
        writer.release()

    print("\nVIDEO PROCESSING COMPLETED")
    print("--------------------------")
    print("Frames processed:", frame_number)
    print("Detected objects:", detection_counts)
    print("Saved output:", OUTPUT_VIDEO)


if __name__ == "__main__":
    main()
