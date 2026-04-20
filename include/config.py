import os
from dotenv import load_dotenv
import boto3
from botocore.client import Config

# Load environment variables once (no network calls)
parent_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
env_path = os.path.join(parent_dir, ".env")
load_dotenv(env_path)

# URLs for API endpoints (static, no I/O)
urls = {
    "url_1": "https://restcountries.com/v3.1/all?fields=name,independent,unMember,startOfWeek,currencies,idd,capital,region,subregion,languages",
    "url_2": "https://restcountries.com/v3.1/all?fields=area,population,continents",
}

# MinIO configuration – just store variables
url_endpoint = os.getenv("MINIO_ENDPOINT", "http://localhost:9000")
access_key = os.getenv("MINIO_ROOT_USER")
secret_key = os.getenv("MINIO_ROOT_PASSWORD")

# Snowflake configuration – just store variables
snow_user = os.getenv("snow_user")
snow_password = os.getenv("snow_password")
snow_account = os.getenv("snow_account")

# Lazy client holder
_MINIO_CLIENT = None

def get_minio_client():
    """Create and return a MinIO client on first call."""
    global _MINIO_CLIENT
    if _MINIO_CLIENT is None:
        _MINIO_CLIENT = boto3.client(
            "s3",
            endpoint_url=url_endpoint,
            aws_access_key_id=access_key,
            aws_secret_access_key=secret_key,
            config=Config(signature_version="s3v4"),
            region_name="us-east-1"
        )
        # Optionally test connection here, but it will happen on first use anyway
        # If you want to keep the test, uncomment:
        # try:
        #     _MINIO_CLIENT.list_buckets()
        # except Exception as e:
        #     print(f"MinIO client test failed: {e}")
        #     _MINIO_CLIENT = None
        #     raise
    return _MINIO_CLIENT