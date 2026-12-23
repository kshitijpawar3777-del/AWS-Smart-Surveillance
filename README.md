\# AWS Smart Surveillance System



An AI-powered video surveillance system combining YOLOv8 object detection, ByteTrack object tracking, FastAPI, and AWS S3 storage.



\## Overview



This project processes surveillance videos locally using GPU acceleration, detects and tracks objects, stores video files and analytics reports in Amazon S3, and provides a web dashboard for reviewing processed footage and tracking analytics.



\## Architecture



1\. \*\*Infrastructure:\*\* AWS EC2, IAM, S3, provisioned using Terraform.

2\. \*\*AI Processing:\*\* YOLOv8 object detection with NVIDIA GPU acceleration.

3\. \*\*Object Tracking:\*\* ByteTrack for persistent object IDs across video frames.

4\. \*\*Backend:\*\* FastAPI application running in Docker on EC2.

5\. \*\*Storage:\*\* Private Amazon S3 bucket for original videos, processed videos, and CSV reports.

6\. \*\*Dashboard:\*\* Browser-based interface for video playback and analytics.



\## Project Structure



```text

AWS-Smart-Surveillance/

├── terraform/

│   ├── main.tf

│   ├── variables.tf

│   └── .terraform.lock.hcl

├── video-ai/

│   ├── src/

│   │   ├── video\_detection.py

│   │   └── object\_tracking.py

│   └── aws\_upload.py

├── .gitignore

└── README.md

```



\## Technologies



\- Python

\- YOLOv8 (Ultralytics)

\- PyTorch

\- OpenCV

\- ByteTrack

\- FastAPI

\- Docker

\- Amazon EC2

\- Amazon S3

\- Terraform

\- Boto3



\## Current Features



\- Video-based object detection.

\- Multi-object tracking with persistent IDs.

\- GPU-accelerated local inference.

\- Upload original and processed videos to S3.

\- Store tracking analytics as CSV reports.

\- FastAPI endpoints for video and report access.

\- Web dashboard for reviewing footage and analytics.



\## Security



\- Private S3 bucket with server-side encryption.

\- IAM-based access to AWS resources.

\- AWS credentials are not stored in this repository.

\- Terraform state files and sensitive configuration files are excluded from Git.



\## Current Scope



The current implementation supports processing recorded video files. Live webcam and real-time camera monitoring are planned enhancements.



\## Disclaimer



This project is intended for educational and demonstration purposes. Ensure appropriate authorization, privacy safeguards, and applicable legal compliance before deploying surveillance systems.



