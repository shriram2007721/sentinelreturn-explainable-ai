"""
02_sql_analysis.py
Loads the orders/returns data into SQLite and runs the analytical SQL
queries required for the report. Saves query results as CSVs and the
raw queries into return_analysis.sql (a required deliverable).
"""

import sqlite3
import pandas as pd

df = pd.read_csv("superstore_orders_returns.csv")

conn = sqlite3.connect("superstore.db")
df.to_sql("orders", conn, if_exists="replace", index=False)

queries = {
    "return_rate_by_category": """
        SELECT Category,
               COUNT(*) AS total_orders,
               SUM(CASE WHEN Returned = 'Yes' THEN 1 ELSE 0 END) AS returned_orders,
               ROUND(100.0 * SUM(CASE WHEN Returned = 'Yes' THEN 1 ELSE 0 END) / COUNT(*), 2) AS return_rate_pct
        FROM orders
        GROUP BY Category
        ORDER BY return_rate_pct DESC;
    """,
    "return_rate_by_subcategory": """
        SELECT Category, "Sub-Category",
               COUNT(*) AS total_orders,
               ROUND(100.0 * SUM(CASE WHEN Returned = 'Yes' THEN 1 ELSE 0 END) / COUNT(*), 2) AS return_rate_pct,
               ROUND(SUM(CASE WHEN Returned = 'Yes' THEN Sales ELSE 0 END), 2) AS revenue_lost_to_returns
        FROM orders
        GROUP BY Category, "Sub-Category"
        ORDER BY return_rate_pct DESC;
    """,
    "return_rate_by_region_segment": """
        SELECT Region, Segment,
               COUNT(*) AS total_orders,
               ROUND(100.0 * SUM(CASE WHEN Returned = 'Yes' THEN 1 ELSE 0 END) / COUNT(*), 2) AS return_rate_pct
        FROM orders
        GROUP BY Region, Segment
        ORDER BY return_rate_pct DESC;
    """,
    "return_rate_by_ship_mode": """
        SELECT "Ship Mode",
               COUNT(*) AS total_orders,
               ROUND(100.0 * SUM(CASE WHEN Returned = 'Yes' THEN 1 ELSE 0 END) / COUNT(*), 2) AS return_rate_pct
        FROM orders
        GROUP BY "Ship Mode"
        ORDER BY return_rate_pct DESC;
    """,
    "top_10_products_by_revenue_lost": """
        SELECT Category, "Sub-Category", Region,
               COUNT(*) AS returned_orders,
               ROUND(SUM(Sales), 2) AS revenue_lost
        FROM orders
        WHERE Returned = 'Yes'
        GROUP BY Category, "Sub-Category", Region
        ORDER BY revenue_lost DESC
        LIMIT 10;
    """,
    "discount_band_return_rate": """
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
    """,
}

# Save queries as a .sql deliverable file
with open("return_analysis.sql", "w") as f:
    f.write("-- SentinelReturn: E-commerce Return Rate Analysis\n")
    f.write("-- SQL Deliverable | DataX Labs Internship\n\n")
    for name, q in queries.items():
        f.write(f"-- Query: {name}\n{q.strip()}\n\n")

# Run each query, print + save results
for name, q in queries.items():
    result = pd.read_sql_query(q, conn)
    result.to_csv(f"sql_result_{name}.csv", index=False)
    print(f"\n=== {name} ===")
    print(result.to_string(index=False))

conn.close()
print("\nSaved return_analysis.sql and all sql_result_*.csv files")
