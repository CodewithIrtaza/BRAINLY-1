"""Live test for Cloudflare R2."""

import os

import boto3
import pytest
from botocore.config import Config

R2_KEYS = ["R2_ACCOUNT_ID", "R2_ACCESS_KEY_ID", "R2_SECRET_ACCESS_KEY", "R2_BUCKET_NAME"]


@pytest.mark.live
@pytest.mark.skipif(
    not all(os.getenv(k) for k in R2_KEYS),
    reason="R2 credentials not set - skipping live R2 test",
)
async def test_r2_head_bucket():
    """Test R2: HEAD /bucket."""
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
    except Exception as e:
        print(f"FAIL: {type(e).__name__}: {e}")
        raise
