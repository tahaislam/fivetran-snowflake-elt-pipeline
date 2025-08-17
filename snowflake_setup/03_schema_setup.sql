-- ====================================================================
-- 03_schema_setup.sql
--
-- Description: Creates all necessary schemas within the project database.
--              MUST BE RUN BY A USER WITH THE SYSADMIN ROLE.
-- ====================================================================

USE ROLE SYSADMIN;
USE DATABASE PROJECT_DB;

-- Bronze Layer: Schemas for raw data from different sources
CREATE SCHEMA IF NOT EXISTS RAW_FIVETRAN_GITHUB;
CREATE SCHEMA IF NOT EXISTS RAW_PYTHON_NYC_TAXI;
CREATE SCHEMA IF NOT EXISTS RAW_PYTHON_JSONPLACEHOLDER;
CREATE SCHEMA IF NOT EXISTS RAW_FIVETRAN_GOOGLE_SHEETS;

-- Silver/Gold Layers: Schemas for transformed data
CREATE SCHEMA IF NOT EXISTS GITHUB_TRANSFORMATIONS; -- For Fivetran's auto-generated models
CREATE SCHEMA IF NOT EXISTS STAGING; -- For custom dbt silver models
CREATE SCHEMA IF NOT EXISTS ANALYTICS; -- For custom dbt gold models

-- PARQUET FILE FORMAT
CREATE OR REPLACE FILE FORMAT PROJECT_DB.RAW_PYTHON_NYC_TAXI.PARQUET_FORMAT
  TYPE = 'PARQUET';
