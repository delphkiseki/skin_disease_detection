import os

import boto3

endpoint = os.environ["AWS_S3_ENDPOINT"]
if not endpoint.startswith(("http://", "https://")):
    endpoint = f"https://{endpoint}"

s3 = boto3.client("s3", endpoint_url=endpoint)
print([b["Name"] for b in s3.list_buckets()["Buckets"]])
