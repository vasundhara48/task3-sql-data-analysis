-- ============================================================
-- queries.sql
-- Task 3: SQL for Data Analysis
-- Database: Ecommerce_SQL_Database (SQLite)
-- Tables: customers, products, orders, order_items
-- ============================================================


-- ------------------------------------------------------------
-- SECTION A: SELECT, WHERE, ORDER BY, GROUP BY
-- ------------------------------------------------------------

-- A1. List all customers from Delhi, newest signups first
SELECT customer_id, name, city, signup_date
FROM customers
WHERE city = 'Delhi'
ORDER BY signup_date DESC;

-- A2. Products priced above 3000, cheapest first
SELECT product_id, product_name, category, price
FROM products
WHERE price > 3000
ORDER BY price ASC;

-- A3. Count of orders placed, grouped by status
SELECT status, COUNT(*) AS total_orders
FROM orders
GROUP BY status
ORDER BY total_orders DESC;

-- A4. Number of products available in each category
SELECT category, COUNT(*) AS product_count
FROM products
GROUP BY category
ORDER BY product_count DESC;


-- ------------------------------------------------------------
-- SECTION B: JOINS (INNER, LEFT, RIGHT)
-- ------------------------------------------------------------

-- B1. INNER JOIN: order line items with customer name and product name
SELECT o.order_id, c.name AS customer_name, p.product_name,
       oi.quantity, oi.unit_price
FROM order_items oi
INNER JOIN orders o   ON oi.order_id = o.order_id
INNER JOIN customers c ON o.customer_id = c.customer_id
INNER JOIN products p  ON oi.product_id = p.product_id
ORDER BY o.order_id
LIMIT 20;

-- B2. LEFT JOIN: every customer, with their orders if any
-- (customers who never ordered will show NULL order info)
SELECT c.customer_id, c.name, o.order_id, o.order_date, o.status
FROM customers c
LEFT JOIN orders o ON c.customer_id = o.customer_id
ORDER BY c.customer_id;

-- B3. Customers who have NEVER placed an order (using LEFT JOIN + IS NULL)
SELECT c.customer_id, c.name, c.email
FROM customers c
LEFT JOIN orders o ON c.customer_id = o.customer_id
WHERE o.order_id IS NULL;

-- B4. RIGHT JOIN: every product, with order-item info if it was ever ordered
-- (products never ordered will show NULL order info)
SELECT p.product_id, p.product_name, oi.order_id, oi.quantity
FROM order_items oi
RIGHT JOIN products p ON oi.product_id = p.product_id
ORDER BY p.product_id;


-- ------------------------------------------------------------
-- SECTION C: SUBQUERIES
-- ------------------------------------------------------------

-- C1. Customers who spent more than the average customer spend
-- (subquery in WHERE)
SELECT customer_id, name, total_spent
FROM (
    SELECT c.customer_id, c.name,
           SUM(oi.quantity * oi.unit_price) AS total_spent
    FROM customers c
    JOIN orders o      ON c.customer_id = o.customer_id
    JOIN order_items oi ON o.order_id = oi.order_id
    GROUP BY c.customer_id, c.name
) AS customer_spend
WHERE total_spent > (
    SELECT AVG(customer_total)
    FROM (
        SELECT SUM(oi2.quantity * oi2.unit_price) AS customer_total
        FROM orders o2
        JOIN order_items oi2 ON o2.order_id = oi2.order_id
        GROUP BY o2.customer_id
    )
)
ORDER BY total_spent DESC;

-- C2. Products priced above the average price of their own category
-- (correlated subquery)
SELECT p1.product_id, p1.product_name, p1.category, p1.price
FROM products p1
WHERE p1.price > (
    SELECT AVG(p2.price)
    FROM products p2
    WHERE p2.category = p1.category
)
ORDER BY p1.category, p1.price DESC;

-- C3. Most recent order for each customer (subquery in FROM)
SELECT c.name, latest.order_id, latest.order_date
FROM customers c
JOIN (
    SELECT customer_id, order_id, order_date,
           ROW_NUMBER() OVER (PARTITION BY customer_id ORDER BY order_date DESC) AS rn
    FROM orders
) latest ON latest.customer_id = c.customer_id AND latest.rn = 1
ORDER BY latest.order_date DESC;


-- ------------------------------------------------------------
-- SECTION D: AGGREGATE FUNCTIONS (SUM, AVG, etc.)
-- ------------------------------------------------------------

-- D1. Total revenue generated (only Delivered orders)
SELECT ROUND(SUM(oi.quantity * oi.unit_price), 2) AS total_revenue
FROM order_items oi
JOIN orders o ON oi.order_id = o.order_id
WHERE o.status = 'Delivered';

-- D2. Average revenue per user (AOV-style metric, all orders)
SELECT ROUND(SUM(oi.quantity * oi.unit_price) * 1.0 / COUNT(DISTINCT o.customer_id), 2)
       AS avg_revenue_per_user
FROM orders o
JOIN order_items oi ON o.order_id = oi.order_id;

-- D3. Revenue and average order value by product category
SELECT p.category,
       ROUND(SUM(oi.quantity * oi.unit_price), 2) AS category_revenue,
       ROUND(AVG(oi.quantity * oi.unit_price), 2) AS avg_line_value,
       COUNT(DISTINCT oi.order_id) AS orders_containing_category
FROM order_items oi
JOIN products p ON oi.product_id = p.product_id
GROUP BY p.category
ORDER BY category_revenue DESC;

-- D4. Top 5 customers by total spend
SELECT c.name, ROUND(SUM(oi.quantity * oi.unit_price), 2) AS total_spent
FROM customers c
JOIN orders o       ON c.customer_id = o.customer_id
JOIN order_items oi ON o.order_id = oi.order_id
GROUP BY c.customer_id, c.name
ORDER BY total_spent DESC
LIMIT 5;

-- D5. Month-over-month revenue trend
SELECT strftime('%Y-%m', o.order_date) AS month,
       ROUND(SUM(oi.quantity * oi.unit_price), 2) AS monthly_revenue
FROM orders o
JOIN order_items oi ON o.order_id = oi.order_id
GROUP BY month
ORDER BY month;


-- ------------------------------------------------------------
-- SECTION E: VIEWS
-- ------------------------------------------------------------

-- E1. A reusable view: order-level revenue with customer info
DROP VIEW IF EXISTS vw_order_revenue;
CREATE VIEW vw_order_revenue AS
SELECT o.order_id, o.order_date, o.status,
       c.customer_id, c.name AS customer_name, c.city,
       SUM(oi.quantity * oi.unit_price) AS order_revenue
FROM orders o
JOIN customers c    ON o.customer_id = c.customer_id
JOIN order_items oi ON o.order_id = oi.order_id
GROUP BY o.order_id, o.order_date, o.status, c.customer_id, c.name, c.city;

-- Query the view: top revenue orders
SELECT * FROM vw_order_revenue
ORDER BY order_revenue DESC
LIMIT 10;

-- E2. A view for customer lifetime value (CLV), built on top of the view above
DROP VIEW IF EXISTS vw_customer_ltv;
CREATE VIEW vw_customer_ltv AS
SELECT customer_id, customer_name, city,
       COUNT(order_id) AS total_orders,
       ROUND(SUM(order_revenue), 2) AS lifetime_value
FROM vw_order_revenue
GROUP BY customer_id, customer_name, city;

SELECT * FROM vw_customer_ltv
ORDER BY lifetime_value DESC
LIMIT 10;


-- ------------------------------------------------------------
-- SECTION F: OPTIMIZE QUERIES WITH INDEXES
-- ------------------------------------------------------------

-- Before indexing, inspect the query plan for a common lookup
EXPLAIN QUERY PLAN
SELECT * FROM orders WHERE customer_id = 5;

-- F1. Index on foreign key columns that are frequently filtered/joined on
CREATE INDEX IF NOT EXISTS idx_orders_customer_id ON orders (customer_id);
CREATE INDEX IF NOT EXISTS idx_order_items_order_id ON order_items (order_id);
CREATE INDEX IF NOT EXISTS idx_order_items_product_id ON order_items (product_id);
CREATE INDEX IF NOT EXISTS idx_orders_status ON orders (status);
CREATE INDEX IF NOT EXISTS idx_products_category ON products (category);

-- After indexing, re-check the query plan -> should now use the index
-- instead of a full table SCAN
EXPLAIN QUERY PLAN
SELECT * FROM orders WHERE customer_id = 5;

-- F2. Composite index example: speeds up status + date range filters together
CREATE INDEX IF NOT EXISTS idx_orders_status_date ON orders (status, order_date);

EXPLAIN QUERY PLAN
SELECT * FROM orders
WHERE status = 'Delivered' AND order_date BETWEEN '2025-01-01' AND '2025-06-30';
