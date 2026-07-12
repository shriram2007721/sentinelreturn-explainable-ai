import nbformat as nbf

nb = nbf.v4.new_notebook()
cells = []

cells.append(nbf.v4.new_markdown_cell(
"""# SentinelReturn: E-commerce Return Rate Reduction Analysis
**DataX Labs Internship Project**

Predicting and explaining product return risk using SQL analysis, XGBoost, and SHAP.

**Sections:**
1. Data Generation / Loading
2. SQL Return-Rate Analysis
3. Feature Engineering & Modeling (Logistic Regression + XGBoost)
4. SHAP Explainability
5. High-Risk Products Export
"""))

cells.append(nbf.v4.new_markdown_cell("## 1. Data Generation\n\nGenerates a realistic Superstore-style order+returns dataset (see script docstring for methodology notes)."))
with open("01_generate_data.py") as f:
    cells.append(nbf.v4.new_code_cell(f.read()))

cells.append(nbf.v4.new_markdown_cell("## 2. SQL Return-Rate Analysis\n\nLoads data into SQLite and runs return-rate/revenue-lost queries."))
with open("02_sql_analysis.py") as f:
    cells.append(nbf.v4.new_code_cell(f.read()))

cells.append(nbf.v4.new_markdown_cell("## 3. Modeling + 4. SHAP Explainability\n\nTrains Logistic Regression baseline + XGBoost model, evaluates, and runs SHAP."))
with open("03_model_shap.py") as f:
    cells.append(nbf.v4.new_code_cell(f.read()))

cells.append(nbf.v4.new_markdown_cell("## 5. View SHAP Summary Plot"))
cells.append(nbf.v4.new_code_cell(
"""from IPython.display import Image
Image('shap_summary_plot.png')"""))

cells.append(nbf.v4.new_markdown_cell("## 6. Preview High-Risk Products"))
cells.append(nbf.v4.new_code_cell(
"""import pandas as pd
high_risk = pd.read_csv('high_risk_products.csv')
high_risk.head(10)"""))

nb['cells'] = cells

with open("SentinelReturn_Analysis.ipynb", "w") as f:
    nbf.write(nb, f)

print("Notebook saved.")
