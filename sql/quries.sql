select * from sales_raw

DROP TABLE sales_raw;

CREATE TABLE sales_raw (
    transaction_id TEXT,
    customer_id TEXT,
    category TEXT,
    item TEXT,
    price_per_unit TEXT,
    quantity TEXT,
    total_spent TEXT,
    payment_method TEXT,
    location TEXT,
    transaction_date TEXT,
    discount_applied TEXT
);


-- Query 1: Total Transactions & Revenue Overview

SELECT 
    COUNT(*) AS total_transactions,
    SUM(total_spent::NUMERIC) AS total_revenue
FROM sales_raw
WHERE total_spent IS NOT NULL AND total_spent != '';

-- Query 2: Data Quality Check (Missing Values Per Column)

SELECT
    COUNT(*) AS total_rows,
    COUNT(*) FILTER (WHERE item IS NULL OR item = '') AS missing_item,
    COUNT(*) FILTER (WHERE category IS NULL OR category = '') AS missing_category,
    COUNT(*) FILTER (WHERE price_per_unit IS NULL OR price_per_unit = '') AS missing_price,
    COUNT(*) FILTER (WHERE quantity IS NULL OR quantity = '') AS missing_quantity,
    COUNT(*) FILTER (WHERE total_spent IS NULL OR total_spent = '') AS missing_total_spent,
    COUNT(*) FILTER (WHERE payment_method IS NULL OR payment_method = '') AS missing_payment,
    COUNT(*) FILTER (WHERE location IS NULL OR location = '') AS missing_location,
    COUNT(*) FILTER (WHERE discount_applied IS NULL OR discount_applied = '') AS missing_discount
FROM sales_raw;


-- Query 3: Fully Dirty Rows Count

SELECT COUNT(*) AS fully_dirty_rows
FROM sales_raw
WHERE (item IS NULL OR item = '')
   OR (price_per_unit IS NULL OR price_per_unit = '')
   OR (quantity IS NULL OR quantity = '')
   OR (total_spent IS NULL OR total_spent = '');


-- Query 4: Category-wise Revenue Analysis

 SELECT 
    category,
    COUNT(*) AS total_transactions,
    SUM(total_spent::NUMERIC) AS total_revenue,
    ROUND(AVG(total_spent::NUMERIC), 2) AS avg_transaction_value
FROM sales_raw
WHERE total_spent IS NOT NULL AND total_spent != ''
GROUP BY category
ORDER BY total_revenue DESC;

-- Query 5: Top 10 Revenue-Generating Items

SELECT 
    item,
    category,
    COUNT(*) AS times_sold,
    SUM(total_spent::NUMERIC) AS item_revenue
FROM sales_raw
WHERE total_spent IS NOT NULL AND total_spent != ''
  AND item IS NOT NULL AND item != ''
GROUP BY item, category
ORDER BY item_revenue DESC
LIMIT 10;

-- Query 6: Payment Method Distribution

SELECT 
    payment_method,
    COUNT(*) AS transaction_count,
    ROUND(COUNT(*) * 100.0 / SUM(COUNT(*)) OVER(), 2) AS percentage
FROM sales_raw
GROUP BY payment_method
ORDER BY transaction_count DESC;


