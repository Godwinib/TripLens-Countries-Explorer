from .config import get_minio_client
import json
from botocore.exceptions import ClientError

def load_to_bucket(data):
    # Get the MinIO client (created only when this function runs)
    client = get_minio_client()
    
    bucket_name = "triplen-bucket"
    folder_name = "bronze"
    object_name = f"{folder_name}/countries_data.json"

    # Check if bucket exists, if not create it
    try:
        client.head_bucket(Bucket=bucket_name)
        print(f"Bucket '{bucket_name}' already exists.")
    except ClientError as e:
        error_code = e.response['Error']['Code']
        if error_code == '404':
            client.create_bucket(Bucket=bucket_name)
            print(f"Bucket '{bucket_name}' created.")
        else:
            print(f"Error checking bucket: {e}")
            return None

    # Convert the data to JSON format
    try:
        data_json = json.dumps(data, ensure_ascii=False, indent=2).encode('utf-8')
        
        # Upload the JSON data to the specified bucket and object name
        client.put_object(
            Bucket=bucket_name, 
            Key=object_name, 
            Body=data_json,
            ContentType='application/json',
        )
        
        print(f"Data successfully uploaded to {bucket_name}/{object_name}")
        
    except Exception as e:
        print(f"Error uploading data: {e}")
        return None

    return None