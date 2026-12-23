
terraform {
  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = "~> 6.0"
    }
  }
}

provider "aws" {
  region  = "ap-southeast-2"
  profile = "terraform-admin"
}

# Find the default VPC
data "aws_vpc" "default" {
  default = true
}

# Find Amazon Linux 2023 AMI
data "aws_ami" "amazon_linux" {
  most_recent = true
  owners      = ["amazon"]

  filter {
    name   = "name"
    values = ["al2023-ami-2023.*-x86_64"]
  }

  filter {
    name   = "architecture"
    values = ["x86_64"]
  }
}

# Register SSH public key
resource "aws_key_pair" "surveillance" {
  key_name   = "surveillance-key"
  public_key = file("${pathexpand("~")}/.ssh/aws-surveillance.pub")
}

# Security group
resource "aws_security_group" "surveillance" {
  name        = "surveillance-security-group"
  description = "SSH access restricted to developer IP"
  vpc_id      = data.aws_vpc.default.id

  ingress {
    description = "SSH"
    from_port   = 22
    to_port     = 22
    protocol    = "tcp"
    cidr_blocks = [var.ssh_allowed_cidr]
  }

  egress {
    from_port   = 0
    to_port     = 0
    protocol    = "-1"
    cidr_blocks = ["0.0.0.0/0"]
  }
}

# EC2 instance
resource "aws_instance" "surveillance_server" {
  ami                    = data.aws_ami.amazon_linux.id
  instance_type          = "t3.micro"
  key_name               = aws_key_pair.surveillance.key_name
  vpc_security_group_ids = [aws_security_group.surveillance.id]
  iam_instance_profile   = aws_iam_instance_profile.surveillance_ec2_profile.name
  credit_specification {
    cpu_credits = "standard"
  }

  root_block_device {
    volume_size           = 8
    volume_type           = "gp3"
    encrypted             = true
    delete_on_termination = true
  }

  tags = {
    Name = "Smart-Surveillance-EC2"
  }
}
# Get AWS account ID for a globally unique S3 bucket name
data "aws_caller_identity" "current" {}

# IAM role that EC2 can assume
resource "aws_iam_role" "surveillance_ec2_role" {
  name = "smart-surveillance-ec2-role"

  assume_role_policy = jsonencode({
    Version = "2012-10-17"
    Statement = [{
      Effect = "Allow"
      Principal = {
        Service = "ec2.amazonaws.com"
      }
      Action = "sts:AssumeRole"
    }]
  })
}

# S3 bucket for surveillance files
resource "aws_s3_bucket" "surveillance_storage" {
  bucket = "smart-surveillance-${data.aws_caller_identity.current.account_id}-ap-southeast-2"

  tags = {
    Name        = "Smart-Surveillance-Storage"
    Environment = "Development"
  }
}

# Block all public access
resource "aws_s3_bucket_public_access_block" "surveillance_storage" {
  bucket = aws_s3_bucket.surveillance_storage.id

  block_public_acls       = true
  block_public_policy     = true
  ignore_public_acls      = true
  restrict_public_buckets = true
}

# Enable server-side encryption
resource "aws_s3_bucket_server_side_encryption_configuration" "surveillance_storage" {
  bucket = aws_s3_bucket.surveillance_storage.id

  rule {
    apply_server_side_encryption_by_default {
      sse_algorithm = "AES256"
    }
  }
}

# Give EC2 permission to access only this S3 bucket
resource "aws_iam_role_policy" "surveillance_s3_policy" {
  name = "smart-surveillance-s3-access"
  role = aws_iam_role.surveillance_ec2_role.id

  policy = jsonencode({
    Version = "2012-10-17"
    Statement = [
      {
        Effect = "Allow"
        Action = [
          "s3:ListBucket"
        ]
        Resource = aws_s3_bucket.surveillance_storage.arn
      },
      {
        Effect = "Allow"
        Action = [
          "s3:GetObject",
          "s3:PutObject",
          "s3:DeleteObject"
        ]
        Resource = "${aws_s3_bucket.surveillance_storage.arn}/*"
      }
    ]
  })
}

# Attach IAM role to EC2 through an instance profile
resource "aws_iam_instance_profile" "surveillance_ec2_profile" {
  name = "smart-surveillance-ec2-profile"
  role = aws_iam_role.surveillance_ec2_role.name
}

