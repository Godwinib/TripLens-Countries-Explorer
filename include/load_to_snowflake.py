import snowflake.connector
from .config import snow_password, snow_user, snow_account, get_minio_client
import os
import tempfile

def transfer_minio_json_to_snowflake(bucket: str, file_key: str, target_table: str) -> None:
    # Get MinIO client (created only when this function runs)
    client = get_minio_client()
    
    # Create Snowflake connection inside the function (not at top-level)
    ctx = snowflake.connector.connect(
        user=snow_user,
        password=snow_password,
        account=snow_account,
        warehouse='COMPUTE_WH',
        database='TRIPLENS',
        schema='RAW'
    )
    cs = ctx.cursor()
    
    temp_dir = tempfile.gettempdir()
    filename = os.path.basename(file_key)
    local_temp_path = os.path.join(temp_dir, filename)
    local_temp_path_unix = local_temp_path.replace('\\', '/')
    
    try:
        # Download the file from MinIO to a local temporary path
        client.download_file(bucket, file_key, local_temp_path)
        print(f"Downloaded {file_key} from bucket {bucket} to {local_temp_path}")
        
        # Create database if it doesn't exist
        cs.execute("CREATE DATABASE IF NOT EXISTS TRIPLENS;")
        print("✅ Database TRIPLENS ready")
        
        # Use the database
        cs.execute("USE DATABASE TRIPLENS;")
        
        # Create RAW schema if it doesn't exist
        cs.execute("CREATE SCHEMA IF NOT EXISTS RAW;")
        print("✅ Schema RAW ready")
        
        # Use the RAW schema
        cs.execute("USE SCHEMA RAW;")
        print("✅ Using schema RAW")
        
        # Create file format
        cs.execute("CREATE OR REPLACE FILE FORMAT TRIPLENS_JSON_FORMAT TYPE = 'JSON';")
        print("✅ File format created")
        
        # Create stage
        cs.execute("CREATE OR REPLACE STAGE TRIPLENS_JSON_STAGE FILE_FORMAT = TRIPLENS_JSON_FORMAT;")
        print("✅ Stage created")
        
        # Create target table
        cs.execute(f"""
            CREATE OR REPLACE TABLE {target_table} (
                ingestion_ts TIMESTAMP_NTZ,
                src_file_name STRING,
                payload VARIANT
            );
        """)
        print(f"✅ Table {target_table} created")
        
        # Put the local file into the internal stage
        put_query = f"PUT file://{local_temp_path_unix} @TRIPLENS_JSON_STAGE AUTO_COMPRESS=TRUE OVERWRITE=TRUE;"
        print(f"Executing PUT command...")
        cs.execute(put_query)
        print("✅ File uploaded to stage")
        
        # Copy JSON data from the stage into the target table
        cs.execute(f"TRUNCATE TABLE {target_table};")
        
        copy_query = f"""
            COPY INTO {target_table} (ingestion_ts, src_file_name, payload)
            FROM (
                SELECT 
                    CURRENT_TIMESTAMP(),
                    METADATA$FILENAME,
                    $1
                FROM @TRIPLENS_JSON_STAGE
            )
            FILE_FORMAT = (TYPE = 'JSON')
            ON_ERROR = 'CONTINUE';
        """
        cs.execute(copy_query)
        print(f"✅ Data successfully loaded from {file_key} into {target_table}")
        
        # Check how many rows were loaded
        cs.execute(f"SELECT COUNT(*) FROM {target_table};")
        count = cs.fetchone()[0]
        print(f"Total rows loaded: {count}")
        
    except Exception as e:
        print(f"❌ Error during transfer: {e}")
        raise
        
    finally:
        # Clean up the local temp file
        if os.path.exists(local_temp_path):
            os.remove(local_temp_path)
            print(f"Cleaned up local temp file: {local_temp_path}")
        # Close Snowflake resources
        cs.close()
        ctx.close()

# Optional: kept for compatibility if your DAG calls it (does nothing now)
def close_connection():
    pass



        
        

           
