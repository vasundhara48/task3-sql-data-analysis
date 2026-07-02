# Task 3 — SQL for Data Analysis
**Elevate Labs — Data Analyst Internship**

## 🎯 Objective
Use SQL queries to extract and analyze data from a database: `SELECT`/`WHERE`/`ORDER BY`/`GROUP BY`,
joins (`INNER`, `LEFT`, `RIGHT`), subqueries, aggregate functions, views, and index-based
query optimization.

## 🛠 Tools
- **SQLite 3** (chosen for a zero-setup, file-based database — works identically with
  MySQL/PostgreSQL with only minor syntax tweaks, noted below)
- Python 3 (only used to generate the synthetic dataset — not required to run the SQL itself)

## 📂 Repository Structure
```
├── schema.sql              # Table definitions (customers, products, orders, order_items)
├── generate_data.py        # Script that generates synthetic data into ecommerce.db
├── queries.sql              # All SQL queries, organized into Sections A–F
├── run_queries.py           # Helper script that runs queries.sql and logs output
├── query_output.log         # Full text output of every query
├── ecommerce.db              # The SQLite database file (Ecommerce_SQL_Database)
├── screenshots/              # Screenshot images of query output, one per section
│   ├── section_A_output.png  # SELECT / WHERE / ORDER BY / GROUP BY
│   ├── section_B_output.png  # JOINS
│   ├── section_C_output.png  # Subqueries
│   ├── section_D_output.png  # Aggregate functions
│   ├── section_E_output.png  # Views
│   └── section_F_output.png  # Indexes & query optimization
└── README.md
```

## 🗃 Dataset
Since no fixed dataset was provided, I built a synthetic **Ecommerce_SQL_Database** with
`generate_data.py`, containing:

| Table          | Rows | Description                                    |
|----------------|------|-------------------------------------------------|
| `customers`    | 60   | Customer name, email, city, signup date         |
| `products`     | 30   | Product name, category, price (5 categories)    |
| `orders`       | 250  | Order date, status (Delivered/Shipped/etc.)     |
| `order_items`  | ~620 | Line items linking orders ↔ products, with qty  |

This mirrors a realistic e-commerce schema: one customer → many orders → many order items → one product each.

## ▶️ How to Reproduce
```bash
# 1. Build the schema + load synthetic data
python3 generate_data.py

# 2. Run every query in queries.sql and log formatted output
python3 run_queries.py

# 3. (Optional) regenerate screenshot images from the log
python3 make_screenshots.py
```
Or open `ecommerce.db` directly in any SQLite browser (e.g. **DB Browser for SQLite**) and
run the statements from `queries.sql` manually.

## 📝 What Each Section Covers (`queries.sql`)

**Section A — SELECT / WHERE / ORDER BY / GROUP BY**
Filtering customers by city, filtering products by price, counting orders by status,
counting products per category.

**Section B — Joins**
- `INNER JOIN` across all 4 tables to build a flat order-line report
- `LEFT JOIN` to list every customer with their orders (including customers with none)
- `LEFT JOIN … WHERE … IS NULL` to find customers who never ordered
- `RIGHT JOIN` to list every product with any order-item info (including unsold products)

**Section C — Subqueries**
- Nested subquery to find customers who spent above the average customer spend
- Correlated subquery to find products priced above their category's average price
- Subquery with `ROW_NUMBER()` window function to get each customer's most recent order

**Section D — Aggregate Functions**
- `SUM()` for total revenue, `AVG()` for revenue-per-user, category-wise revenue,
  top-5 customers by spend, and a month-over-month revenue trend

**Section E — Views**
- `vw_order_revenue`: order-level revenue joined with customer info
- `vw_customer_ltv`: customer lifetime value, built on top of the first view

**Section F — Indexes & Optimization**
- `EXPLAIN QUERY PLAN` before indexing shows a full table `SCAN`
- After adding indexes on foreign keys / filter columns, the same query plan shows
  `SEARCH ... USING INDEX` instead — proof the index is being used
- A composite index (`status, order_date`) to speed up combined filters

> **Note on MySQL/PostgreSQL:** the only SQLite-specific syntax used is `strftime()` for
> the month-over-month query (D5) and `IF NOT EXISTS` in `CREATE INDEX`. In MySQL, swap
> `strftime('%Y-%m', order_date)` for `DATE_FORMAT(order_date, '%Y-%m')`; in PostgreSQL, use
> `TO_CHAR(order_date, 'YYYY-MM')`. Everything else is standard ANSI SQL.

## 💡 Outcome
Learned to manipulate and query structured data using SQL — from basic filtering to joins,
subqueries, aggregation, views, and using `EXPLAIN QUERY PLAN` to verify that indexes
actually change how the database engine executes a query.

---

## 🎤 Interview Questions

**1. What is the difference between WHERE and HAVING?**
`WHERE` filters individual rows *before* any grouping happens, and it cannot reference
aggregate functions. `HAVING` filters *after* `GROUP BY` has produced grouped rows, so it's
used to filter on aggregate results (e.g. `HAVING SUM(quantity) > 10`).

**2. What are the different types of joins?**
- `INNER JOIN` — only rows with matches in both tables
- `LEFT JOIN` (LEFT OUTER JOIN) — all rows from the left table, matched rows from the right
  (NULLs where there's no match)
- `RIGHT JOIN` (RIGHT OUTER JOIN) — all rows from the right table, matched rows from the left
- `FULL OUTER JOIN` — all rows from both tables, matched where possible (not supported
  natively in MySQL/SQLite — emulated via `LEFT JOIN UNION RIGHT JOIN`)
- `CROSS JOIN` — Cartesian product of both tables (every row × every row)
- `SELF JOIN` — a table joined to itself (e.g. comparing employees to their managers
  in the same table)

**3. How do you calculate average revenue per user in SQL?**
Join orders to order_items, compute total revenue with `SUM(quantity * unit_price)`, and
divide by the count of *distinct* customers:
```sql
SELECT SUM(oi.quantity * oi.unit_price) * 1.0 / COUNT(DISTINCT o.customer_id) AS avg_revenue_per_user
FROM orders o
JOIN order_items oi ON o.order_id = oi.order_id;
```
The `* 1.0` avoids integer division truncation in databases where `SUM`/`COUNT` are integer types.

**4. What are subqueries?**
A subquery is a query nested inside another query — in `SELECT`, `FROM`, `WHERE`, or `HAVING`.
It runs first (or, if correlated, once per outer row) and its result is used by the outer
query. Useful for filtering on aggregated values, building temporary derived tables, or
checking existence (`EXISTS`/`IN`).

**5. How do you optimize a SQL query?**
- Add indexes on columns used in `JOIN`, `WHERE`, and `ORDER BY`
- Use `EXPLAIN` / `EXPLAIN QUERY PLAN` to check whether the engine is scanning or seeking
- Avoid `SELECT *`; only fetch needed columns
- Filter early (`WHERE` before `JOIN` where possible) to reduce row counts
- Avoid functions on indexed columns in `WHERE` (e.g. `WHERE YEAR(order_date)=2025`
  disables the index — filter with a date range instead)
- Use composite indexes when filtering on multiple columns together
- Periodically analyze/vacuum the database so the query planner has fresh statistics

**6. What is a view in SQL?**
A view is a saved, named SQL query that behaves like a virtual table — it doesn't store data
itself (unless it's a materialized view), but re-runs its underlying query every time it's
selected from. Views are useful for reusing complex joins/aggregations, simplifying reporting
queries, and restricting which columns/rows users can see.

**7. How would you handle null values in SQL?**
- Use `IS NULL` / `IS NOT NULL` for comparisons (never `= NULL`, which always evaluates to
  unknown/false)
- Use `COALESCE(column, default_value)` (or `IFNULL` in MySQL/SQLite) to substitute a
  default when a value is missing
- Be careful with aggregates: `SUM`/`AVG`/`COUNT(column)` ignore NULLs, but `COUNT(*)`
  counts all rows regardless
- Use `LEFT JOIN ... WHERE x IS NULL` to find unmatched rows (as done in query B3 to find
  customers with no orders)
- Decide, per column, whether NULL should mean "unknown," "not applicable," or be replaced
  entirely at data-entry time with a default
