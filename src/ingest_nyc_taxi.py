import os
import requests
import pandas as pd
import snowflake.connector
from pathlib import Path

# --- Configuration ---
# Best practice: Use environment variables for credentials
SNOWFLAKE_USER = os.getenv("SNOWFLAKE_USER")
SNOWFLAKE_PASSWORD = os.getenv("SNOWFLAKE_PASSWORD")
SNOWFLAKE_ACCOUNT = os.getenv("SNOWFLAKE_ACCOUNT")
SNOWFLAKE_WAREHOUSE = "COMPUTE_WH"
SNOWFLAKE_DATABASE = "PROJECT_DB"
SNOWFLAKE_SCHEMA = "RAW_PYTHON_NYC_TAXI"
SNOWFLAKE_TABLE = "YELLOW_TRIPDATA_2024_01"

# URL for the January 2024 Yellow Taxi trip data Parquet file
TAXI_DATA_URL = "https://d37ci6vzurychx.cloudfront.net/trip-data/yellow_tripdata_2024-01.parquet"


def download_and_save_parquet(url: str, save_path: Path):
    """Downloads a file from a URL and saves it to a local path."""
    print(f"Downloading data from {url}...")
    try:
        response = requests.get(url, stream=True)
        response.raise_for_status()
        with open(save_path, 'wb') as f:
            for chunk in response.iter_content(chunk_size=8192):
                f.write(chunk)
        print(f"Successfully downloaded and saved data to {save_path}")
        return True
    except requests.exceptions.RequestException as e:
        print(f"Error downloading data: {e}")
        return False


def load_parquet_to_snowflake(parquet_file_path: Path):
    """
    Uses PUT and COPY to load a local Parquet file into a Snowflake table.
    This method infers the table schema from the Parquet file itself.
    """
    if not parquet_file_path.exists():
        print(f"File not found at {parquet_file_path}. Exiting.")
        return

    conn = None
    try:
        conn = snowflake.connector.connect(
            user=SNOWFLAKE_USER,
            password=SNOWFLAKE_PASSWORD,
            account=SNOWFLAKE_ACCOUNT,
            warehouse=SNOWFLAKE_WAREHOUSE,
            database=SNOWFLAKE_DATABASE
        )
        print("Successfully connected to Snowflake.")
        
        cursor = conn.cursor()

        # Set context
        cursor.execute(f"USE SCHEMA {SNOWFLAKE_SCHEMA}")
        cursor.execute("CREATE OR REPLACE STAGE nyc_taxi_stage")

        # PUT the local Parquet file into the Snowflake internal stage
        stage_name = "@nyc_taxi_stage"
        print(f"Uploading {parquet_file_path} to stage {stage_name}...")
        put_command = f"PUT file://{parquet_file_path.resolve()} {stage_name} OVERWRITE=TRUE"
        cursor.execute(put_command)
        print("File uploaded successfully.")

        # --- FIX IS HERE ---
        # Use the named file format you created in your setup script
        file_format_name = "PARQUET_FORMAT"
        
        # Infer the schema from the staged Parquet file
        infer_schema_query = f"""
            SELECT ARRAY_AGG(OBJECT_CONSTRUCT(*)) 
            FROM TABLE(
                INFER_SCHEMA(
                    LOCATION=>'{stage_name}/{parquet_file_path.name}', 
                    FILE_FORMAT=>'{file_format_name}'
                )
            )
        """
        cursor.execute(f"CREATE OR REPLACE TABLE {SNOWFLAKE_TABLE} USING TEMPLATE ({infer_schema_query})")
        print(f"Table {SNOWFLAKE_TABLE} created with inferred schema.")

        # COPY the data from the staged file into the target table
        print(f"Copying data into table {SNOWFLAKE_TABLE}...")
        copy_command = f"""
            COPY INTO {SNOWFLAKE_TABLE}
            FROM {stage_name}/{parquet_file_path.name}
            FILE_FORMAT = (TYPE = 'PARQUET')
            MATCH_BY_COLUMN_NAME = 'CASE_INSENSITIVE'
            ON_ERROR = 'SKIP_FILE';
        """
        cursor.execute(copy_command)
        print("Data loaded successfully into Snowflake table.")

    except Exception as e:
        print(f"An error occurred: {e}")
    finally:
        # Clean up the local file
        if parquet_file_path.exists():
            parquet_file_path.unlink()
            print(f"Cleaned up local file: {parquet_file_path}")
        
        if conn:
            conn.close()
            print("Snowflake connection closed.")

def main():
    """Main function to run the EL process for NYC Taxi data."""
    if not all([SNOWFLAKE_USER, SNOWFLAKE_PASSWORD, SNOWFLAKE_ACCOUNT]):
        print("Error: Snowflake environment variables are not set.")
        return
        
    data_dir = Path("data")
    data_dir.mkdir(exist_ok=True)
    local_file_path = data_dir / "yellow_tripdata_2024-01.parquet"

    if download_and_save_parquet(TAXI_DATA_URL, local_file_path):
        load_parquet_to_snowflake(local_file_path)


if __name__ == "__main__":
    main()
