
from pathlib import Path
import csv
import cv2
import torch
from ultralytics import YOLO

BASE_DIR = Path(__file__).resolve().parent.parent

INPUT_VIDEO = BASE_DIR / "input" / "test_video.mp4"
OUTPUT_DIR = BASE_DIR / "output"
OUTPUT_VIDEO = OUTPUT_DIR / "tracked_video.mp4"
OUTPUT_CSV = OUTPUT_DIR / "tracking_log.csv"

TARGET_CLASSES = [0, 1, 2, 3, 5, 7]

def main():
    OUTPUT_DIR.mkdir(exist_ok=True)

    if not INPUT_VIDEO.exists():
        raise FileNotFoundError(f"Video not found: {INPUT_VIDEO}")

    if not torch.cuda.is_available():
        raise RuntimeError("CUDA GPU is unavailable.")

    print("Loading YOLOv8 Nano...")
    model = YOLO("yolov8n.pt")

    print("GPU:", torch.cuda.get_device_name(0))

    cap = cv2.VideoCapture(str(INPUT_VIDEO))

    if not cap.isOpened():
        raise RuntimeError("Could not open input video.")

    fps = cap.get(cv2.CAP_PROP_FPS) or 25.0
    width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))

    writer = cv2.VideoWriter(
        str(OUTPUT_VIDEO),
        cv2.VideoWriter_fourcc(*"mp4v"),
        fps,
        (width, height)
    )

    if not writer.isOpened():
        cap.release()
        raise RuntimeError("Could not create output video.")

    tracked_ids = set()
    frame_number = 0

    try:
        with open(OUTPUT_CSV, "w", newline="", encoding="utf-8") as csv_file:
            csv_writer = csv.writer(csv_file)

            csv_writer.writerow([
                "frame",
                "timestamp_seconds",
                "track_id",
                "class_name",
                "confidence"
            ])

            while True:
                success, frame = cap.read()

                if not success:
                    break

                results = model.track(
                    source=frame,
                    persist=True,
                    tracker="bytetrack.yaml",
                    classes=TARGET_CLASSES,
                    conf=0.35,
                    imgsz=640,
                    device=0,
                    verbose=False
                )

                result = results[0]
                annotated_frame = result.plot()

                if result.boxes is not None and result.boxes.id is not None:
                    boxes = result.boxes
                    ids = boxes.id.int().cpu().tolist()
                    classes = boxes.cls.int().cpu().tolist()
                    confidences = boxes.conf.cpu().tolist()

                    timestamp = frame_number / fps

                    for track_id, class_id, confidence in zip(
                        ids, classes, confidences
                    ):
                        tracked_ids.add(track_id)

                        csv_writer.writerow([
                            frame_number,
                            round(timestamp, 3),
                            track_id,
                            model.names[class_id],
                            round(confidence, 4)
                        ])

                writer.write(annotated_frame)
                frame_number += 1

                if frame_number % 30 == 0:
                    print(
                        f"Tracked {frame_number}/{total_frames} frames"
                    )

    finally:
        cap.release()
        writer.release()

    print("\nTRACKING COMPLETED")
    print("------------------")
    print("Frames processed:", frame_number)
    print("Unique track IDs:", len(tracked_ids))
    print("Tracked video:", OUTPUT_VIDEO)
    print("Tracking CSV:", OUTPUT_CSV)


if __name__ == "__main__":
    main()
