-- =========================================
-- 0. QUICK SANITY CHECK
-- =========================================
SELECT * FROM fact_orders LIMIT 10;


-- =========================================
-- 1. TOTAL REVENUE
-- =========================================
SELECT SUM(price * quantity) AS total_revenue
FROM fact_orders;


-- =========================================
-- 2. DAILY REVENUE TREND
-- =========================================
SELECT 
    order_date,
    SUM(price * quantity) AS daily_revenue
FROM fact_orders
GROUP BY order_date
ORDER BY order_date;


-- =========================================
-- 3. TOP 10 CUSTOMERS BY SPEND
-- =========================================
SELECT 
    customer_id,
    SUM(price * quantity) AS total_spent
FROM fact_orders
GROUP BY customer_id
ORDER BY total_spent DESC
LIMIT 10;


-- =========================================
-- 4. CUSTOMER RANKING (WINDOW FUNCTION)
-- =========================================
SELECT 
    customer_id,
    SUM(price * quantity) AS total_spent,
    RANK() OVER (ORDER BY SUM(price * quantity) DESC) AS rank
FROM fact_orders
GROUP BY customer_id;


-- =========================================
-- 5. TOP 10 PRODUCTS BY REVENUE
-- =========================================
SELECT 
    product_id,
    SUM(price * quantity) AS revenue
FROM fact_orders
GROUP BY product_id
ORDER BY revenue DESC
LIMIT 10;


-- =========================================
-- 6. MONTHLY REVENUE
-- =========================================
SELECT 
    DATE_TRUNC('month', order_date) AS month,
    SUM(price * quantity) AS revenue
FROM fact_orders
GROUP BY month
ORDER BY month;


-- =========================================
-- 7. RUNNING (CUMULATIVE) REVENUE
-- =========================================
SELECT 
    order_date,
    SUM(price * quantity) AS daily_revenue,
    SUM(SUM(price * quantity)) OVER (ORDER BY order_date) AS running_total
FROM fact_orders
GROUP BY order_date
ORDER BY order_date;


-- =========================================
-- 8. AVERAGE ORDER VALUE (AOV)
-- =========================================
SELECT 
    AVG(order_total) AS avg_order_value
FROM (
    SELECT 
        order_id,
        SUM(price * quantity) AS order_total
    FROM fact_orders
    GROUP BY order_id
) t;


-- =========================================
-- 9. CUSTOMER ORDER FREQUENCY
-- =========================================
SELECT 
    customer_id,
    COUNT(DISTINCT order_id) AS total_orders
FROM fact_orders
GROUP BY customer_id
ORDER BY total_orders DESC;


-- =========================================
-- 10. FIRST PURCHASE DATE (COHORT BASE)
-- =========================================
SELECT 
    customer_id,
    MIN(order_date) AS first_order_date
FROM fact_orders
GROUP BY customer_id;