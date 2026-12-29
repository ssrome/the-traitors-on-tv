import boto3
from dotenv import load_dotenv
import os

def get_dynamodb_resource():
    endpoint_url=os.getenv("DYNAMODB_ENDPOINT_URL")
    region=os.getenv("AWS_REGION", "eu-west-1")

    if endpoint_url:
        return boto3.resource(
            'dynamodb',
            endpoint_url=endpoint_url,
            region_name=region,
            aws_access_key_id="dummy",
            aws_secret_access_key="dummy",
            aws_session_token=None,
            )
    return boto3.resource('dynamodb')
