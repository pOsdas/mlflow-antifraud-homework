import os
import time

import boto3
from botocore.exceptions import BotoCoreError, ClientError

client = boto3.client(
    "s3",
    endpoint_url="http://minio:9000",
    aws_access_key_id=os.environ["AWS_ACCESS_KEY_ID"],
    aws_secret_access_key=os.environ["AWS_SECRET_ACCESS_KEY"],
    region_name="us-east-1",
)
for _attempt in range(60):
    try:
        client.head_bucket(Bucket="mlflow")
        break
    except ClientError as error:
        if error.response["Error"]["Code"] in {"404", "NoSuchBucket"}:
            client.create_bucket(Bucket="mlflow")
            break
        if error.response["Error"]["Code"] in {"403", "AccessDenied"}:
            raise
    except BotoCoreError:
        pass
    time.sleep(2)
else:
    raise RuntimeError("MinIO did not become ready")
print("Bucket mlflow is ready")
