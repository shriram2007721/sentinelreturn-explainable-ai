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

## Top 15 Interview Questions — Answered for This Project

**1. What business problem does this project solve?**
It predicts which orders are likely to be returned before they ship, so a retailer can flag risky orders (e.g., apply stricter return policies or better product-fit info) and reduce reverse-logistics cost.

**2. Why XGBoost over a simpler model?**
Return behavior is driven by non-linear interactions (e.g., high discount *and* Furniture *and* Standard shipping compounds risk). Tree-based boosting captures these interactions better than logistic regression, which is why it was kept as a baseline for comparison rather than the final model.

**3. Why is recall more important than precision here?**
Missing a genuinely high-risk order (false negative) costs more than double-checking a low-risk one (false positive) — a missed return still costs the full reverse-logistics expense, so the model favors catching more true positives even at some precision cost.

**4. How did you handle class imbalance?**
Used `scale_pos_weight` in XGBoost (ratio of negative to positive class) and `class_weight='balanced'` in the logistic regression baseline, rather than oversampling, to avoid introducing synthetic bias into training data.

**5. What is SHAP and why did you use it?**
SHAP (SHapley Additive exPlanations) attributes each prediction to its input features using game-theoretic Shapley values. It was used so business stakeholders can trust *why* an order is flagged, not just the score itself — critical for a model that will influence real shipping decisions.

**6. What did SHAP reveal that raw SQL analysis didn't?**
SQL showed *which groups* (e.g., Furniture) have higher return rates in aggregate. SHAP showed *how much each individual feature contributes* to a specific order's risk score, including interaction effects like how discount amplifies risk differently across categories.

**7. How do you validate the model isn't overfitting?**
Used a held-out 20% test split, stratified on the target, and compared train vs. test metrics; ROC-AUC and F1 were computed only on unseen test data.

**8. What's the difference between the SQL analysis and the ML model here?**
SQL answers "what happened" (descriptive) — return rate by category, region, etc. The ML model answers "what's likely to happen" (predictive) for a specific new order.

**9. How would you deploy this in production?**
Wrap the trained model behind an API (the Flask app is a working prototype of this), call it at checkout or order-confirmation time, and log predictions vs. actual outcomes to monitor drift.

**10. What features mattered most, and why?**
Discount, Sub-Category, and Profit were the top SHAP features — high discounts often signal quality/fit mismatch, some sub-categories (Bookcases, Tables) have inherently higher return rates due to size/assembly issues, and low/negative profit orders correlate with problem orders.

**11. How would you improve this model further?**
Add customer-level features (return history, account age), text data from product reviews, or time-series seasonality; also try LightGBM or a calibrated probability model for better-calibrated risk scores.

**12. Why build both a dashboard and a live prediction app?**
The dashboard answers historical/strategic questions for leadership ("where are we losing money?"). The Flask app answers an operational, per-order question ("should we flag *this* order right now?") — different audiences, different tools.

**13. How did you calculate revenue lost to returns?**
Summed `Sales` for all orders where `Returned = 'Yes'`, grouped by category/sub-category/region, via SQL.

**14. What would you tell a merchandising team based on these findings?**
Cap or restrict discounts above 20-30% on high-return sub-categories like Bookcases and Tables, since return rate more than triples at 40%+ discount versus no discount.

**15. What was the hardest part of this project?**
Balancing model recall against precision for an imbalanced target, and making SHAP output genuinely readable for a non-technical audience rather than just a raw feature-importance list.
