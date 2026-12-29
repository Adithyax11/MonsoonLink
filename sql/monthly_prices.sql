CREATE SCHEMA IF NOT EXISTS clean;
DROP TABLE IF EXISTS clean.monthly_prices;

CREATE TABLE clean.monthly_prices AS
WITH parsed AS (
    SELECT state, commodity, market,
           date_trunc('month', arrival_date)::date AS month,
           CASE WHEN modal_price ~ '^[0-9]+(\.[0-9]+)?$'
                THEN modal_price::numeric END AS price
    FROM raw.mandi_prices
),
monthly AS (
    SELECT state, commodity, month,
           percentile_cont(0.5) WITHIN GROUP (ORDER BY price) AS median_price,
           count(*) AS n_records,
           count(DISTINCT market) AS n_markets
    FROM parsed
    WHERE price > 0
    GROUP BY state, commodity, month
)
SELECT * FROM monthly
WHERE (state, commodity) IN (
    SELECT state, commodity FROM monthly
    GROUP BY state, commodity
    HAVING count(*) >= 120
);

SELECT count(*) AS total_rows,
       count(DISTINCT (state, commodity)) AS pairs
FROM clean.monthly_prices;