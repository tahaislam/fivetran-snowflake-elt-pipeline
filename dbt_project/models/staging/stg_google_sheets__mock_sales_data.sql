-- This model cleans and prepares the raw mock sales data from Google Sheets.

SELECT
    "ORDER_ID" AS order_id,
    "CUSTOMER_EMAIL" AS customer_email,
    "PRODUCT" AS product,
    "AMOUNT" AS amount,
    "ORDER_DATE"::date AS order_date
FROM
    {{ source('google_sheets', 'mock_sales_data') }}