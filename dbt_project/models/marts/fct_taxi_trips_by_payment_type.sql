-- This model aggregates the taxi trip data to summarize metrics by payment type.
-- It is materialized as a table for better query performance.

{{
  config(
    materialized='table'
  )
}}

WITH trip_data AS (
    SELECT * FROM {{ ref('stg_nyc_taxi__yellow_tripdata') }}
)

SELECT
    payment_type,
    -- A case statement to make the payment type more readable
    CASE
        WHEN payment_type = 1 THEN 'Credit card'
        WHEN payment_type = 2 THEN 'Cash'
        WHEN payment_type = 3 THEN 'No charge'
        WHEN payment_type = 4 THEN 'Dispute'
        WHEN payment_type = 5 THEN 'Unknown'
        WHEN payment_type = 6 THEN 'Voided trip'
        ELSE 'Other'
    END AS payment_type_description,
    COUNT(vendor_id) AS number_of_trips,
    SUM(total_amount) AS total_revenue,
    AVG(trip_distance) AS average_trip_distance,
    AVG(tip_amount) AS average_tip_amount
FROM
    trip_data
GROUP BY
    payment_type,
    payment_type_description
ORDER BY
    number_of_trips DESC
