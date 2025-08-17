import os
import requests
import pandas as pd
from sqlalchemy import create_engine, text
from snowflake.sqlalchemy import URL

# --- Configuration ---
SNOWFLAKE_USER = os.getenv("SNOWFLAKE_USER")
SNOWFLAKE_PASSWORD = os.getenv("SNOWFLAKE_PASSWORD")
SNOWFLAKE_ACCOUNT = os.getenv("SNOWFLAKE_ACCOUNT")
SNOWFLAKE_WAREHOUSE = "COMPUTE_WH"
SNOWFLAKE_DATABASE = "PROJECT_DB"
SNOWFLAKE_SCHEMA = "RAW_PYTHON_JSONPLACEHOLDER"
SNOWFLAKE_TABLE = "JSONPLACEHOLDER_USERS"

# API endpoint for user data
API_URL = "https://jsonplaceholder.typicode.com/users"


def fetch_data(url: str) -> pd.DataFrame:
    """Fetches data from the specified API and returns it as a pandas DataFrame."""
    print(f"Fetching data from {url}...")
    try:
        response = requests.get(url)
        # Raise an exception for bad status codes (4xx or 5xx)
        response.raise_for_status()
        data = response.json()
        
        # Normalize the nested 'address' and 'company' dictionaries
        df = pd.json_normalize(data)
        
        # Clean up column names (lowercase, no special chars)
        df.columns = [col.lower().replace('.', '_') for col in df.columns]
        
        print("Data fetched and processed successfully.")
        return df
    except requests.exceptions.RequestException as e:
        print(f"Error fetching data: {e}")
        return None


def load_data_to_snowflake(df: pd.DataFrame):
    """Loads a pandas DataFrame into a specified Snowflake table."""
    if df is None or df.empty:
        print("No data to load. Exiting.")
        return

    print(f"Preparing to load data into {SNOWFLAKE_DATABASE}.{SNOWFLAKE_SCHEMA}.{SNOWFLAKE_TABLE}...")

    engine = create_engine(URL(
        account=SNOWFLAKE_ACCOUNT,
        user=SNOWFLAKE_USER,
        password=SNOWFLAKE_PASSWORD,
        database=SNOWFLAKE_DATABASE,
        schema=SNOWFLAKE_SCHEMA,
        warehouse=SNOWFLAKE_WAREHOUSE,
    ))

    try:
        with engine.connect() as connection:
            # Create the schema if it doesn't already exist
            print(f"Ensuring schema '{SNOWFLAKE_SCHEMA}' exists...")
            connection.execute(text(f"CREATE SCHEMA IF NOT EXISTS {SNOWFLAKE_DATABASE}.{SNOWFLAKE_SCHEMA}"))
            
            print("Loading data... This may take a moment.")
            df.to_sql(
                SNOWFLAKE_TABLE.lower(),
                con=connection,
                if_exists="replace",
                index=False,
                chunksize=1000
            )
            
            connection.commit()
            print("Data loaded and transaction committed successfully.")

    except Exception as e:
        print(f"An error occurred: {e}")

def main():
    """Main function to run the EL process."""
    if not all([SNOWFLAKE_USER, SNOWFLAKE_PASSWORD, SNOWFLAKE_ACCOUNT]):
        print("Error: Snowflake environment variables are not set.")
        print("Please set SNOWFLAKE_USER, SNOWFLAKE_PASSWORD, and SNOWFLAKE_ACCOUNT.")
        return
        
    user_data_df = fetch_data(API_URL)
    load_data_to_snowflake(user_data_df)


if __name__ == "__main__":
    main()