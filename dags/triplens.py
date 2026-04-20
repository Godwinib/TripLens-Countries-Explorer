import sys
import os
from datetime import datetime, timedelta
from airflow import DAG
from airflow.decorators import task

# Add project root to sys.path so 'include' package is found
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from include.extract import api_connect
from include.load_to_bucket import load_to_bucket
from include.load_to_snowflake import transfer_minio_json_to_snowflake, close_connection

default_args = {
    'owner': 'Triplens',
    'start_date': datetime(2024, 6, 1),
    'retries': 1,
    'retry_delay': timedelta(minutes=1),
}

@task
def extract_data_from_api():
    api_response = api_connect()
    return api_response

@task
def load_data_to_minio(api_response):
    load_to_bucket(api_response)

@task
def load_data_to_snowflake():
    transfer_minio_json_to_snowflake(
        bucket="triplen-bucket",
        file_key="bronze/countries_data.json",
        target_table="COUNTRIES_RAW"
    )
    close_connection()

with DAG(
    dag_id='triplens-explorer',
    description="Triplens Countries Explorer",
    default_args=default_args,
    schedule_interval='@hourly',   # moved here, correct key
    catchup=False,
    tags=['triplens-explorer', 'tourism', 'minio', 'snowflake', 'dbt']
) as dag:

    extracted = extract_data_from_api()
    loaded_minio = load_data_to_minio(extracted)
    loaded_snowflake = load_data_to_snowflake()

    # Dependencies
    extracted >> loaded_minio >> loaded_snowflake
    
    