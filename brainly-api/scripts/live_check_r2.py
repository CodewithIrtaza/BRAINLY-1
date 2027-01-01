#!/usr/bin/env python
"""Live check for Cloudflare R2."""

import os
import sys

import boto3
from botocore.config import Config


def main():
    required = ["R2_ACCOUNT_ID", "R2_ACCESS_KEY_ID", "R2_SECRET_ACCESS_KEY", "R2_BUCKET_NAME"]
    if not all(os.getenv(k) for k in required):
        print("SKIP: R2 credentials not set")
        return 0

    s3 = boto3.client(
        "s3",
        endpoint_url=f"https://{os.environ['R2_ACCOUNT_ID']}.r2.cloudflarestorage.com",
        aws_access_key_id=os.environ["R2_ACCESS_KEY_ID"],
        aws_secret_access_key=os.environ["R2_SECRET_ACCESS_KEY"],
        config=Config(signature_version="s3v4"),
        region_name="auto",
    )
    try:
        response = s3.head_bucket(Bucket=os.environ["R2_BUCKET_NAME"])
        assert response["ResponseMetadata"]["HTTPStatusCode"] == 200
        print("OK: HEAD /bucket")
        return 0
    except Exception as e:
        print(f"FAIL: {type(e).__name__}: {e}")
        return 1


if __name__ == "__main__":
    sys.exit(main())
