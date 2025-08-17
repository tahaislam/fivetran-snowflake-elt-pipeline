-- This model aggregates mock sales data to the daily level.
-- It is materialized as a table for performance.

{{
  config(
    materialized='table'
  )
}}

SELECT
    order_date,
    COUNT(order_id) AS number_of_orders,
    SUM(amount) AS total_sales_amount
FROM
    {{ ref('stg_google_sheets__mock_sales_data') }}
GROUP BY
    order_date
ORDER BY
    order_date