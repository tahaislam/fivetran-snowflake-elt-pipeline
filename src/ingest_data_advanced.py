import os
import requests
import pandas as pd
import snowflake.connector
from pathlib import Path

# --- Configuration ---
SNOWFLAKE_USER = os.getenv("SNOWFLAKE_USER")
SNOWFLAKE_PASSWORD = os.getenv("SNOWFLAKE_PASSWORD")
SNOWFLAKE_ACCOUNT = os.getenv("SNOWFLAKE_ACCOUNT")
SNOWFLAKE_WAREHOUSE = "COMPUTE_WH"
SNOWFLAKE_DATABASE = "PROJECT_DB"
SNOWFLAKE_SCHEMA = "RAW_PYTHON_JSONPLACEHOLDER"
SNOWFLAKE_TABLE = "JSONPLACEHOLDER_USERS_PARQUET"

# API endpoint for user data
API_URL = "https://jsonplaceholder.typicode.com/users"


def fetch_data(url: str) -> pd.DataFrame:
    """Fetches data from the specified API and returns it as a pandas DataFrame."""
    print(f"Fetching data from {url}...")
    try:
        response = requests.get(url)
        response.raise_for_status()
        data = response.json()
        
        df = pd.json_normalize(data)
        
        # Clean up column names using a list comprehension
        df.columns = [col.lower().replace('.', '_') for col in df.columns]
        
        print("Data fetched and processed successfully.")
        return df
    except requests.exceptions.RequestException as e:
        print(f"Error fetching data: {e}")
        return None

def load_data_with_put_copy(df: pd.DataFrame):
    """
    Saves a DataFrame to a local Parquet file, then uses PUT and COPY 
    to load it into a Snowflake table. This is the recommended method for large files.
    """
    if df is None or df.empty:
        print("No data to load. Exiting.")
        return

    # Create a local directory to store the Parquet file
    data_dir = Path("data")
    data_dir.mkdir(exist_ok=True)
    parquet_file_path = data_dir / f"{SNOWFLAKE_TABLE.lower()}.parquet"

    # Save the DataFrame to a Parquet file
    print(f"Saving data to local Parquet file: {parquet_file_path}")
    df.to_parquet(parquet_file_path, index=False)

    conn = None
    try:
        # Establish connection using the native Snowflake connector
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
        cursor.execute(f"USE WAREHOUSE {SNOWFLAKE_WAREHOUSE}")
        cursor.execute(f"USE DATABASE {SNOWFLAKE_DATABASE}")
        
        # Create schema and stage if they don't exist
        cursor.execute(f"CREATE SCHEMA IF NOT EXISTS {SNOWFLAKE_SCHEMA}")
        cursor.execute(f"USE SCHEMA {SNOWFLAKE_SCHEMA}")
        cursor.execute("CREATE OR REPLACE STAGE python_stage")

        # Map pandas dtypes to Snowflake SQL types
        dtype_mapping = {
            'int64': 'NUMBER',
            'float64': 'FLOAT',
            'object': 'VARCHAR',
            'bool': 'BOOLEAN',
            'datetime64[ns]': 'TIMESTAMP_NTZ'
        }
        # Generate the column definitions for the CREATE TABLE statement
        column_definitions = ", ".join([f'"{col}" {dtype_mapping.get(str(dtype), "VARCHAR")}' for col, dtype in df.dtypes.items()])

        # Create or replace the table to ensure the schema is always correct
        create_table_command = f"CREATE OR REPLACE TABLE {SNOWFLAKE_TABLE} ({column_definitions})"
        print(f"Ensuring table '{SNOWFLAKE_TABLE}' exists with the correct schema...")
        cursor.execute(create_table_command)
        print("Table created/replaced successfully.")

        # PUT the local Parquet file into the Snowflake internal stage
        stage_name = "@python_stage"
        print(f"Uploading {parquet_file_path} to stage {stage_name}...")
        # OVERWRITE=TRUE to make the script runnable multiple times
        put_command = f"PUT file://{parquet_file_path.resolve()} {stage_name} OVERWRITE=TRUE"
        cursor.execute(put_command)
        print("File uploaded successfully.")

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
        
        # Close the connection
        if conn:
            conn.close()
            print("Snowflake connection closed.")

def main():
    """Main function to run the EL process."""
    if not all([SNOWFLAKE_USER, SNOWFLAKE_PASSWORD, SNOWFLAKE_ACCOUNT]):
        print("Error: Snowflake environment variables are not set.")
        print("Please set SNOWFLAKE_USER, SNOWFLAKE_PASSWORD, and SNOWFLAKE_ACCOUNT.")
        return
        
    user_data_df = fetch_data(API_URL)
    load_data_with_put_copy(user_data_df)


if __name__ == "__main__":
    main()
