"""
01_generate_data.py
Generates a realistic Superstore-style e-commerce order + returns dataset.

Note: A live "Sample Superstore + Returns" file could not be pulled from an
open source inside this sandboxed environment, so this script builds a
synthetic dataset using the SAME schema, categories, sub-categories, regions,
segments and ship modes as the real Kaggle "Sample Superstore" dataset, with
return probabilities modeled on realistic retail patterns:
  - Furniture (Tables, Bookcases) return more than office supplies
  - Higher discount -> higher return probability
  - Standard Class shipping -> slightly higher returns than same-day/first
  - Consumer segment returns marginally more than corporate/home office
This keeps the project fully reproducible while behaving like real retail data.
"""

import numpy as np
import pandas as pd

np.random.seed(42)

N = 9994  # matches real Superstore order-row count

categories = {
    "Furniture": ["Bookcases", "Chairs", "Tables", "Furnishings"],
    "Office Supplies": ["Labels", "Storage", "Art", "Binders", "Paper",
                         "Envelopes", "Fasteners", "Supplies"],
    "Technology": ["Phones", "Machines", "Accessories", "Copiers"],
}

regions = ["East", "West", "Central", "South"]
segments = ["Consumer", "Corporate", "Home Office"]
ship_modes = ["Standard Class", "Second Class", "First Class", "Same Day"]

rows = []
for i in range(N):
    cat = np.random.choice(list(categories.keys()), p=[0.22, 0.60, 0.18])
    sub_cat = np.random.choice(categories[cat])
    region = np.random.choice(regions, p=[0.28, 0.27, 0.25, 0.20])
    segment = np.random.choice(segments, p=[0.51, 0.30, 0.19])
    ship_mode = np.random.choice(ship_modes, p=[0.60, 0.19, 0.15, 0.06])

    discount = np.random.choice([0, 0.1, 0.15, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8],
                                 p=[0.40, 0.12, 0.10, 0.12, 0.08, 0.06, 0.05, 0.03, 0.02, 0.02])
    quantity = np.random.randint(1, 15)
    base_price = {
        "Furniture": np.random.uniform(60, 900),
        "Office Supplies": np.random.uniform(3, 120),
        "Technology": np.random.uniform(50, 1800),
    }[cat]
    sales = round(base_price * quantity * (1 - discount * 0.3), 2)

    profit_margin_base = {
        "Furniture": 0.05, "Office Supplies": 0.18, "Technology": 0.12
    }[cat]
    profit = round(sales * (profit_margin_base - discount * 0.6), 2)

    order_to_ship_days = {
        "Same Day": 0, "First Class": np.random.randint(1, 3),
        "Second Class": np.random.randint(2, 5), "Standard Class": np.random.randint(3, 8)
    }[ship_mode]

    order_date = pd.Timestamp("2023-01-01") + pd.Timedelta(days=int(np.random.uniform(0, 700)))
    ship_date = order_date + pd.Timedelta(days=order_to_ship_days)

    # ---- realistic return probability model ----
    p = 0.06  # base return rate
    if sub_cat in ["Tables", "Bookcases"]:
        p += 0.16
    elif cat == "Furniture":
        p += 0.06
    elif cat == "Technology":
        p += 0.03

    p += discount * 0.28          # heavy discounts -> more returns (impulse/quality mismatch)
    if ship_mode == "Standard Class":
        p += 0.02
    if segment == "Consumer":
        p += 0.02
    if profit < 0:
        p += 0.10                 # loss-making orders tend to be problem orders
    if quantity >= 10:
        p += 0.03

    p = min(max(p, 0.01), 0.9)
    returned = np.random.binomial(1, p)

    rows.append({
        "Order ID": f"ORD-{100000+i}",
        "Order Date": order_date.date(),
        "Ship Date": ship_date.date(),
        "Ship Mode": ship_mode,
        "Segment": segment,
        "Region": region,
        "Category": cat,
        "Sub-Category": sub_cat,
        "Sales": sales,
        "Quantity": quantity,
        "Discount": discount,
        "Profit": profit,
        "Order to Ship Days": order_to_ship_days,
        "Returned": "Yes" if returned else "No",
    })

df = pd.DataFrame(rows)
df.to_csv("superstore_orders_returns.csv", index=False)
print("Saved superstore_orders_returns.csv")
print(df.shape)
print(df["Returned"].value_counts(normalize=True))
