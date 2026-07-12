-- SentinelReturn: E-commerce Return Rate Analysis
-- SQL Deliverable | DataX Labs Internship

-- Query: return_rate_by_category
SELECT Category,
               COUNT(*) AS total_orders,
               SUM(CASE WHEN Returned = 'Yes' THEN 1 ELSE 0 END) AS returned_orders,
               ROUND(100.0 * SUM(CASE WHEN Returned = 'Yes' THEN 1 ELSE 0 END) / COUNT(*), 2) AS return_rate_pct
        FROM orders
        GROUP BY Category
        ORDER BY return_rate_pct DESC;

-- Query: return_rate_by_subcategory
SELECT Category, "Sub-Category",
               COUNT(*) AS total_orders,
               ROUND(100.0 * SUM(CASE WHEN Returned = 'Yes' THEN 1 ELSE 0 END) / COUNT(*), 2) AS return_rate_pct,
               ROUND(SUM(CASE WHEN Returned = 'Yes' THEN Sales ELSE 0 END), 2) AS revenue_lost_to_returns
        FROM orders
        GROUP BY Category, "Sub-Category"
        ORDER BY return_rate_pct DESC;

-- Query: return_rate_by_region_segment
SELECT Region, Segment,
               COUNT(*) AS total_orders,
               ROUND(100.0 * SUM(CASE WHEN Returned = 'Yes' THEN 1 ELSE 0 END) / COUNT(*), 2) AS return_rate_pct
        FROM orders
        GROUP BY Region, Segment
        ORDER BY return_rate_pct DESC;

-- Query: return_rate_by_ship_mode
SELECT "Ship Mode",
               COUNT(*) AS total_orders,
               ROUND(100.0 * SUM(CASE WHEN Returned = 'Yes' THEN 1 ELSE 0 END) / COUNT(*), 2) AS return_rate_pct
        FROM orders
        GROUP BY "Ship Mode"
        ORDER BY return_rate_pct DESC;

-- Query: top_10_products_by_revenue_lost
SELECT Category, "Sub-Category", Region,
               COUNT(*) AS returned_orders,
               ROUND(SUM(Sales), 2) AS revenue_lost
        FROM orders
        WHERE Returned = 'Yes'
        GROUP BY Category, "Sub-Category", Region
        ORDER BY revenue_lost DESC
        LIMIT 10;

-- Query: discount_band_return_rate
SELECT
          CASE
            WHEN Discount = 0 THEN '0% (No Discount)'
            WHEN Discount <= 0.2 THEN '1-20%'
            WHEN Discount <= 0.4 THEN '21-40%'
            ELSE '40%+'
          END AS discount_band,
          COUNT(*) AS total_orders,
          ROUND(100.0 * SUM(CASE WHEN Returned = 'Yes' THEN 1 ELSE 0 END) / COUNT(*), 2) AS return_rate_pct
        FROM orders
        GROUP BY discount_band
        ORDER BY return_rate_pct DESC;

