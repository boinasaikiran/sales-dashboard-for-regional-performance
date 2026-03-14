-- ============================================================
-- sales_analysis.sql
-- Sales Dashboard for Regional Performance
-- All queries used for Power BI dataset preparation & analysis
-- ============================================================
-- Tables: sales, products, returns
-- Tool:   SQLite / PostgreSQL / MySQL compatible
-- ============================================================


-- ────────────────────────────────────────────
-- 1. TABLE SETUP (SQLite)
-- ────────────────────────────────────────────

CREATE TABLE IF NOT EXISTS products (
    product_id   TEXT PRIMARY KEY,
    product_name TEXT,
    category     TEXT,
    unit_price   REAL,
    cost_price   REAL
);

CREATE TABLE IF NOT EXISTS sales (
    sale_id     TEXT PRIMARY KEY,
    date        TEXT,
    month       TEXT,
    quarter     TEXT,
    region      TEXT,
    product_id  TEXT,
    category    TEXT,
    quantity    INTEGER,
    revenue     REAL,
    salesperson TEXT,
    FOREIGN KEY (product_id) REFERENCES products(product_id)
);

CREATE TABLE IF NOT EXISTS returns (
    return_id     TEXT PRIMARY KEY,
    sale_id       TEXT,
    return_date   TEXT,
    region        TEXT,
    product_id    TEXT,
    category      TEXT,
    revenue       REAL,
    return_reason TEXT,
    FOREIGN KEY (sale_id)     REFERENCES sales(sale_id),
    FOREIGN KEY (product_id)  REFERENCES products(product_id)
);


-- ────────────────────────────────────────────
-- 2. CORE JOIN — Analysis-Ready Master Dataset
-- ────────────────────────────────────────────
-- Joins all 3 tables into one flat view for Power BI import

CREATE VIEW IF NOT EXISTS vw_sales_master AS
SELECT
    s.sale_id,
    s.date,
    s.month,
    s.quarter,
    s.region,
    s.salesperson,
    s.quantity,
    s.revenue                                           AS gross_revenue,
    p.product_name,
    p.category,
    p.unit_price,
    p.cost_price,
    ROUND((p.unit_price - p.cost_price) * s.quantity, 2) AS gross_profit,
    CASE WHEN r.return_id IS NOT NULL THEN 1 ELSE 0 END  AS is_returned,
    r.return_reason
FROM sales s
JOIN  products p ON s.product_id = p.product_id
LEFT JOIN returns r ON s.sale_id  = r.sale_id;


-- ────────────────────────────────────────────
-- 3. KPI QUERIES
-- ────────────────────────────────────────────

-- KPI 1: Total Revenue
SELECT ROUND(SUM(revenue), 2) AS total_revenue FROM sales;

-- KPI 2: Total Orders
SELECT COUNT(sale_id) AS total_orders FROM sales;

-- KPI 3: Average Order Value
SELECT ROUND(AVG(revenue), 2) AS avg_order_value FROM sales;

-- KPI 4: Total Returns
SELECT COUNT(return_id) AS total_returns FROM returns;

-- KPI 5: Return Rate (%)
SELECT ROUND(COUNT(r.return_id) * 100.0 / COUNT(s.sale_id), 2) AS return_rate_pct
FROM sales s
LEFT JOIN returns r ON s.sale_id = r.sale_id;

-- KPI 6: Total Gross Profit
SELECT ROUND(SUM((p.unit_price - p.cost_price) * s.quantity), 2) AS total_profit
FROM sales s
JOIN products p ON s.product_id = p.product_id;

-- KPI 7: Revenue by Region
SELECT region,
       ROUND(SUM(revenue), 2)    AS total_revenue,
       COUNT(sale_id)             AS total_orders,
       ROUND(AVG(revenue), 2)    AS avg_order_value
FROM sales
GROUP BY region
ORDER BY total_revenue DESC;

-- KPI 8: Revenue by Category
SELECT category,
       ROUND(SUM(revenue), 2) AS total_revenue,
       COUNT(sale_id)          AS total_orders
FROM sales
GROUP BY category
ORDER BY total_revenue DESC;

-- KPI 9: Monthly Revenue Trend
SELECT month,
       ROUND(SUM(revenue), 2) AS monthly_revenue,
       COUNT(sale_id)          AS monthly_orders
FROM sales
GROUP BY month
ORDER BY MIN(date);

-- KPI 10: Quarterly Performance
SELECT quarter,
       ROUND(SUM(revenue), 2) AS quarterly_revenue,
       COUNT(sale_id)          AS orders
FROM sales
GROUP BY quarter
ORDER BY quarter;


-- ────────────────────────────────────────────
-- 4. REGIONAL ANALYSIS
-- ────────────────────────────────────────────

-- Regional performance by month (for slicer/drill-down)
SELECT region,
       month,
       ROUND(SUM(revenue), 2) AS revenue,
       COUNT(sale_id)          AS orders
FROM sales
GROUP BY region, month
ORDER BY region, MIN(date);

-- South region month-over-month comparison (festival drop detection)
SELECT month,
       ROUND(SUM(revenue), 2)  AS south_revenue,
       COUNT(sale_id)           AS orders,
       LAG(ROUND(SUM(revenue), 2))
           OVER (ORDER BY MIN(date))   AS prev_month_revenue,
       ROUND(
           (SUM(revenue) - LAG(SUM(revenue)) OVER (ORDER BY MIN(date)))
           * 100.0
           / LAG(SUM(revenue)) OVER (ORDER BY MIN(date)), 2
       ) AS mom_growth_pct
FROM sales
WHERE region = 'South'
GROUP BY month
ORDER BY MIN(date);

-- Top salesperson per region
SELECT region, salesperson,
       ROUND(SUM(revenue), 2) AS revenue
FROM sales
GROUP BY region, salesperson
HAVING revenue = (
    SELECT MAX(sub_rev)
    FROM (
        SELECT region AS r, salesperson AS sp,
               SUM(revenue) AS sub_rev
        FROM sales
        GROUP BY region, salesperson
    )
    WHERE r = sales.region
)
ORDER BY region;


-- ────────────────────────────────────────────
-- 5. RETURN TREND ANALYSIS
-- ────────────────────────────────────────────

-- Returns by region
SELECT region,
       COUNT(return_id)          AS total_returns,
       ROUND(SUM(revenue), 2)   AS returned_revenue
FROM returns
GROUP BY region
ORDER BY total_returns DESC;

-- Returns by reason
SELECT return_reason,
       COUNT(return_id) AS count,
       ROUND(COUNT(return_id) * 100.0 /
             (SELECT COUNT(*) FROM returns), 2) AS pct
FROM returns
GROUP BY return_reason
ORDER BY count DESC;

-- Return rate by category
SELECT s.category,
       COUNT(DISTINCT s.sale_id)   AS total_sales,
       COUNT(DISTINCT r.return_id) AS returns,
       ROUND(COUNT(DISTINCT r.return_id) * 100.0
             / COUNT(DISTINCT s.sale_id), 2) AS return_rate_pct
FROM sales s
LEFT JOIN returns r ON s.sale_id = r.sale_id
GROUP BY s.category
ORDER BY return_rate_pct DESC;


-- ────────────────────────────────────────────
-- 6. PRODUCT PERFORMANCE
-- ────────────────────────────────────────────

-- Top 10 products by revenue
SELECT p.product_name, p.category,
       ROUND(SUM(s.revenue), 2)   AS total_revenue,
       SUM(s.quantity)             AS units_sold
FROM sales s
JOIN products p ON s.product_id = p.product_id
GROUP BY p.product_name, p.category
ORDER BY total_revenue DESC
LIMIT 10;

-- Bottom 10 products
SELECT p.product_name, p.category,
       ROUND(SUM(s.revenue), 2) AS total_revenue
FROM sales s
JOIN products p ON s.product_id = p.product_id
GROUP BY p.product_name, p.category
ORDER BY total_revenue ASC
LIMIT 10;

-- Profit margin by category
SELECT p.category,
       ROUND(SUM(s.revenue), 2)                                         AS revenue,
       ROUND(SUM((p.unit_price - p.cost_price) * s.quantity), 2)        AS profit,
       ROUND(SUM((p.unit_price - p.cost_price) * s.quantity)
             * 100.0 / SUM(s.revenue), 2)                               AS margin_pct
FROM sales s
JOIN products p ON s.product_id = p.product_id
GROUP BY p.category
ORDER BY margin_pct DESC;
