
import boto3
from pathlib import Path
from botocore.exceptions import ClientError

BUCKET_NAME = "smart-surveillance-808101329551-ap-southeast-2"
REGION = "ap-southeast-2"

BASE_DIR = Path(__file__).resolve().parent

FILES = {
    "input/test_video.mp4": "videos/original/test_video.mp4",
    "output/tracked_video.mp4": "videos/processed/tracked_video.mp4",
    "output/tracking_log.csv": "reports/tracking_log.csv",
}

def main():
    s3 = boto3.client("s3", region_name=REGION)

    for local_path, s3_key in FILES.items():
        file_path = BASE_DIR / local_path

        if not file_path.exists():
            print(f"File not found: {file_path}")
            continue

        print(f"Uploading: {local_path}")

        try:
            s3.upload_file(
                str(file_path),
                BUCKET_NAME,
                s3_key
            )
            print(f"SUCCESS: s3://{BUCKET_NAME}/{s3_key}")

        except ClientError as error:
            print(f"UPLOAD FAILED: {error}")

    print("\nUpload process finished.")

if __name__ == "__main__":
    main()
