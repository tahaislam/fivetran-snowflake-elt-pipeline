# Modern Data Pipeline Portfolio Project

This project demonstrates a complete, end-to-end data engineering pipeline, showcasing a variety of modern tools and techniques. It covers automated and custom data ingestion, cloud data warehousing, multi-layered data transformation, and two distinct orchestration patterns (local development and cloud-native automation).

## 🚀 Project Overview
The goal of this project is to provide a hands-on implementation of a modern data stack, handling multiple data sources with different ingestion strategies and transformation logic.

### Key Use Cases Implemented:

1. Custom API Ingestion (Python): Scripts to pull data from public APIs (JSONPlaceholder, NYC Taxi) and load it into Snowflake using both direct and staged loading patterns.

2. Automated ELT (Fivetran + dbt): A local development workflow using Fivetran to ingest data from Google Sheets and GitHub, with transformations managed by a local dbt project.

3. Cloud-Native Orchestration (Snowflake Streams & Tasks): A fully automated, serverless pipeline that uses Snowflake's native features to transform Google Sheets data as soon as it arrives.

## 🛠️ Tech Stack

* Data Ingestion: Fivetran, Python (requests, pandas, snowflake-connector-python)
* Data Warehouse: Snowflake
* Data Transformation: dbt (Data Build Tool)
* Orchestration: Snowflake Streams & Tasks, Local CLI execution
* Data Sources: Google Sheets, GitHub API, JSONPlaceholder API, NYC Taxi Dataset

## 🏛️ Architecture
The pipeline uses multiple paths to land data in a centralized Snowflake database. Raw data is stored in dedicated "bronze" schemas, then transformed by dbt or Snowflake Tasks into "silver" (staging) and "gold" (analytics) layers.

```mermaid
graph TD
    subgraph "Data Sources"
        A[Google Sheets];
        B[GitHub API];
        C[JSONPlaceholder API];
        D[NYC Taxi Data];
    end

    subgraph "Ingestion & Loading"
        E[Fivetran Connectors];
        F["Custom Python Scripts"];
    end

    subgraph "Snowflake: PROJECT_DB"
        subgraph "Bronze Layer (Raw Data)"
            G[RAW_FIVETRAN_GOOGLE_SHEETS];
            H[RAW_FIVETRAN_GITHUB];
            I[RAW_PYTHON_JSONPLACEHOLDER];
            J[RAW_PYTHON_NYC_TAXI];
        end

        subgraph "Transformation Workflows"
            T1["dbt Local Development"];
            T2["Snowflake Native Automation"];
        end

        subgraph "Silver Layer (Staging)"
            K["STAGING Schema (dbt Views)"];
        end

        subgraph "Gold Layer (Analytics)"
            L["ANALYTICS Schema (dbt Tables)"];
            M[ANALYTICS.FCT_DAILY_SALES_AUTOMATED];
        end
    end

    A --> E --> G;
    B --> E --> H;
    C --> F --> I;
    D --> F --> J;

    G --> T1;
    H --> T1;
    I --> T1;
    J --> T1;

    T1 --> K;
    K --> L;

    G --> T2 --> M;
```

## 📂 Final Project Structure

```
.
├── dbt_project/
│   ├── models/
│   │   ├── staging/
│   │   │   ├── sources.yml
│   │   │   ├── stg_github__pull_request.sql
│   │   │   └── stg_google_sheets__mock_sales_data.sql
│   │   └── marts/
│   │       ├── fct_daily_sales.sql
│   │       └── fct_prs_merged_on_sales_days.sql
│   ├── macros/
│   │   └── generate_schema_name.sql
│   └── dbt_project.yml
├── src/                     # Custom Python ingestion scripts
│   ├── ingest_data.py
│   ├── ingest_advanced.py
│   └── ingest_nyc_taxi.py
├── snowflake_setup/         # One-time Snowflake setup scripts
│   ├── 01_warehouse_setup.sql
│   ├── 02_database_setup.sql
│   ├── 03_schema_setup.sql
│   ├── 04_roles_setup.sql
│   └── 05_orchestration_setup.sql
├── .gitignore
├── README.md
├── requirements.txt
└── run_setup.sh
```

## ⚙️ Setup & Installation

### Prerequisites

* A Snowflake free trial account.
* A Fivetran free trial account.
* Python 3.8+ and venv.
* SnowSQL and dbt installed.

### 1. Environment Setup
Clone the repository and set up the Python environment.

```bash
# Clone the repository
git clone [https://github.com/](https://github.com/)[Your-Username]/[Your-Repo-Name].git
cd [Your-Repo-Name]

# Create and activate a Python virtual environment
python -m venv venv
source venv/bin/activate # On macOS/Linux
# venv\Scripts\activate  # On Windows

# Install required dependencies
pip install -r requirements.txt
```

### 2. Set Environment Variables
This project requires environment variables for secure credential management. Set the following in your terminal session:

* `SNOWSQL_USER`, `SNOWSQL_PWD`, `SNOWSQL_ACCOUNT`
* `SNOWFLAKE_USER`, `SNOWFLAKE_PASSWORD`, `SNOWFLAKE_ACCOUNT`

### 3. Snowflake Setup
Run the setup script to create all necessary Snowflake objects (database, schemas, roles, etc.).
**Important:** You must edit `snowflake_setup/04_roles_setup.sql` to replace the placeholder password and username before running.

```bash
bash run_setup.sh
```

### 4. Fivetran Setup

1. Set up a Destination in Fivetran pointing to your PROJECT_DB in Snowflake, using the `FIVETRAN_SERVICE_USER` credentials.
2. Create a Google Sheets Connector and set its destination schema to `RAW_FIVETRAN_GOOGLE_SHEETS`.
3. Create a GitHub Connector and set its destination schema to `RAW_FIVETRAN_GITHUB`.
4. Run the initial sync for both connectors.

## 🚀 Running the Pipelines

### Pipeline 1: Custom Python Ingestion

Run the Python scripts to ingest data from public APIs.

```bash
# Run the simple, direct-load script for JSONPlaceholder data
python src/ingest_data.py

# Run the advanced, staged-load script for NYC Taxi data
python src/ingest_nyc_taxi.py
```

### Pipeline 2: dbt Local Development

Transform the raw data from Fivetran and the Python scripts using your local dbt project.

```bash
# Navigate to your dbt project folder
cd dbt_project

# dbt run will build all staging and marts models
dbt run

# Run data quality tests
dbt test
```

### Pipeline 3: Snowflake Native Automation

This pipeline runs entirely in the cloud. After the initial setup, it requires no local intervention.

1. Run the `05_orchestration_setup.sql` script to create the Stream and Task on the raw Google Sheets table.

```bash
snowsql -f snowflake_setup/05_orchestration_setup.sql
```

2. To test it, add a new row to your source Google Sheet and trigger a Fivetran sync. The data will automatically be processed and loaded into the `FCT_DAILY_SALES_AUTOMATED` table within 5 minutes.