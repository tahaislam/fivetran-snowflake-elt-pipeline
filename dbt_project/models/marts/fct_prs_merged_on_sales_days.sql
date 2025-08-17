-- This model joins pull requests with sales data to find PRs
-- that were merged on a day when a sale occurred.

{{
  config(
    materialized='table'
  )
}}

WITH pull_requests AS (
    SELECT * FROM {{ ref('stg_github__pull_request') }}
),

sales AS (
    SELECT * FROM {{ ref('stg_google_sheets__mock_sales_data') }}
)

SELECT
    pull_requests.pull_request_id,
    -- pull_requests.pr_number,
    pull_requests.merged_at_utc,
    sales.order_id,
    sales.product,
    sales.amount
FROM
    pull_requests
INNER JOIN
    sales ON DATE(pull_requests.merged_at_utc) = sales.order_date
WHERE
    pull_requests.draft = FALSE