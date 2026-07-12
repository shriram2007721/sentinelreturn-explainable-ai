# SentinelReturn — E-commerce Return Rate Reduction Analysis

**DataX Labs Internship Project | Explainable AI for Return-Risk Prediction**

Predicts which orders are likely to be returned and explains *why*, using SQL analysis, XGBoost, and SHAP — extending the same explainable-AI theme as the SentinelNet intrusion detection project.

---

## What's in this submission

| File | Purpose |
|---|---|
| `superstore_orders_returns.csv` | Order + return dataset used for analysis |
| `01_generate_data.py` | Generates the dataset |
| `02_sql_analysis.py` | Runs all SQL return-rate queries |
| `return_analysis.sql` | **Deliverable:** raw SQL queries |
| `sql_result_*.csv` | Query outputs |
| `03_model_shap.py` | Trains model, runs SHAP, exports high-risk list |
| `SentinelReturn_Analysis.ipynb` | **Deliverable:** full Python notebook (all steps combined) |
| `high_risk_products.csv` | **Deliverable:** flagged high-risk orders |
| `model_accuracy_report.txt` | Model accuracy report + confusion matrix |
| `shap_summary_plot.png`, `shap_feature_importance_bar.png`, `shap_force_plot_high_risk_order.png` | SHAP explainability visuals |
| `return_risk_dashboard.html` | **Deliverable:** interactive return-risk dashboard (open directly in any browser) |
| `app.py` + `templates/index.html` | **Bonus:** Flask live return-risk calculator |
| `04_generate_report.py` / `SentinelReturn_Project_Report.pdf` | **Deliverable:** 2-page project report |

---

## How to run the Flask Return Risk Calculator

```powershell
# from the project folder, in PowerShell
pip install flask pandas scikit-learn xgboost shap joblib
python app.py
```

Then open **http://127.0.0.1:5000** in your browser. Fill in order details and get a live return-risk score with a SHAP explanation.

The dashboard (`return_risk_dashboard.html`) needs no server — just double-click it to open in a browser.

---


