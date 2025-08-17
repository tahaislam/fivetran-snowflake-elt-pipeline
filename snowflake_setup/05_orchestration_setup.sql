-- ====================================================================
-- 05_orchestration_setup.sql
--
-- Description: Creates a self-contained, automated pipeline using
--              Snowflake Streams and Tasks. This pipeline reads
--              directly from the raw source data and builds a final
--              analytics table without any dependency on dbt.
--              MUST BE RUN BY A USER WITH THE SYSADMIN ROLE.
-- ====================================================================

USE ROLE SYSADMIN;
USE DATABASE PROJECT_DB;
USE WAREHOUSE COMPUTE_WH;

-- ----------------------------------------------------------------------------
-- Google Sheets Automated Pipeline
-- ----------------------------------------------------------------------------

-- Step 1: Create a Stream on the raw Google Sheets table.
-- This stream will track any new rows loaded by Fivetran.
CREATE OR REPLACE STREAM GOOGLE_SHEETS_STREAM
  ON TABLE PROJECT_DB.RAW_FIVETRAN_GOOGLE_SHEETS.MOCK_SALES_DATA
  APPEND_ONLY = TRUE;


-- Step 2: Create the final target table if it doesn't exist.
-- This is the "gold" table that our automated task will populate.
CREATE TABLE IF NOT EXISTS PROJECT_DB.ANALYTICS.FCT_DAILY_SALES_AUTOMATED (
    order_date DATE,
    number_of_orders NUMBER,
    total_sales_amount NUMBER(38, 2)
);


-- Step 3: Create a Task to process new data from the stream.
-- This task runs every 5 minutes but only consumes credits if the stream has new data.
CREATE OR REPLACE TASK RUN_AUTOMATED_GSHEETS_PIPELINE
  WAREHOUSE = COMPUTE_WH
  SCHEDULE = '5 MINUTE'
WHEN
  SYSTEM$STREAM_HAS_DATA('GOOGLE_SHEETS_STREAM')
AS
  -- This MERGE statement performs the full bronze-to-gold transformation.
  MERGE INTO PROJECT_DB.ANALYTICS.FCT_DAILY_SALES_AUTOMATED AS target
  USING (
    -- This subquery first cleans the raw data (staging/silver) and then aggregates it (marts/gold).
    WITH staged_data AS (
      -- Silver Layer: Clean and standardize data directly from the stream
      SELECT
        "ORDER_ID" AS order_id,
        "CUSTOMER_EMAIL" AS customer_email,
        "PRODUCT" AS product,
        "AMOUNT" AS amount,
        "ORDER_DATE"::date AS order_date
      FROM GOOGLE_SHEETS_STREAM -- Read only from the new data in the stream
    )
    -- Gold Layer: Aggregate the clean data to the daily level
    SELECT
        order_date,
        COUNT(order_id) AS number_of_orders,
        SUM(amount) AS total_sales_amount
    FROM staged_data
    GROUP BY order_date
  ) AS source
  ON target.order_date = source.order_date
  -- When a date matches, update the daily totals
  WHEN MATCHED THEN
    UPDATE SET
      target.number_of_orders = target.number_of_orders + source.number_of_orders,
      target.total_sales_amount = target.total_sales_amount + source.total_sales_amount
  -- When a new date appears, insert a new daily record
  WHEN NOT MATCHED THEN
    INSERT (order_date, number_of_orders, total_sales_amount)
    VALUES (source.order_date, source.number_of_orders, source.total_sales_amount);


-- Step 4: Resume the task to activate it.
-- Note: A task is created in a 'suspended' state by default.
ALTER TASK RUN_AUTOMATED_GSHEETS_PIPELINE RESUME;
