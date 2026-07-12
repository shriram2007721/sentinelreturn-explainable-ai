"""
03_model_shap.py
Trains an XGBoost classifier to predict return probability, evaluates it,
then runs SHAP for explainability (the differentiating piece of this
project). Saves the trained model + encoders (for the Flask app),
SHAP plots, and the high-risk-products deliverable CSV.
"""

import pandas as pd
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import shap
import joblib

from sklearn.model_selection import train_test_split
from sklearn.preprocessing import LabelEncoder
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (accuracy_score, precision_score, recall_score,
                              f1_score, roc_auc_score, confusion_matrix,
                              classification_report)
from xgboost import XGBClassifier

df = pd.read_csv("superstore_orders_returns.csv")
df["Returned_flag"] = (df["Returned"] == "Yes").astype(int)

cat_cols = ["Ship Mode", "Segment", "Region", "Category", "Sub-Category"]
num_cols = ["Sales", "Quantity", "Discount", "Profit", "Order to Ship Days"]

encoders = {}
X = df.copy()
for c in cat_cols:
    le = LabelEncoder()
    X[c] = le.fit_transform(X[c])
    encoders[c] = le

feature_cols = cat_cols + num_cols
X_feat = X[feature_cols]
y = X["Returned_flag"]

X_train, X_test, y_train, y_test = train_test_split(
    X_feat, y, test_size=0.2, random_state=42, stratify=y
)

# ---- Baseline: Logistic Regression ----
logreg = LogisticRegression(max_iter=1000, class_weight="balanced")
logreg.fit(X_train, y_train)
lr_pred = logreg.predict(X_test)
print("=== Logistic Regression (baseline) ===")
print("Accuracy:", round(accuracy_score(y_test, lr_pred), 3))
print("ROC-AUC:", round(roc_auc_score(y_test, logreg.predict_proba(X_test)[:, 1]), 3))

# ---- Main model: XGBoost ----
scale_pos_weight = (y_train == 0).sum() / (y_train == 1).sum()
xgb = XGBClassifier(
    n_estimators=300, max_depth=5, learning_rate=0.05,
    subsample=0.8, colsample_bytree=0.8,
    scale_pos_weight=scale_pos_weight,
    eval_metric="logloss", random_state=42
)
xgb.fit(X_train, y_train)
xgb_pred = xgb.predict(X_test)
xgb_proba = xgb.predict_proba(X_test)[:, 1]

print("\n=== XGBoost (main model) ===")
acc = accuracy_score(y_test, xgb_pred)
prec = precision_score(y_test, xgb_pred)
rec = recall_score(y_test, xgb_pred)
f1 = f1_score(y_test, xgb_pred)
auc = roc_auc_score(y_test, xgb_proba)
print(f"Accuracy:  {acc:.3f}")
print(f"Precision: {prec:.3f}")
print(f"Recall:    {rec:.3f}")
print(f"F1 Score:  {f1:.3f}")
print(f"ROC-AUC:   {auc:.3f}")
print("\nConfusion Matrix:\n", confusion_matrix(y_test, xgb_pred))
print("\n", classification_report(y_test, xgb_pred))

with open("model_accuracy_report.txt", "w") as f:
    f.write("RETURN RISK MODEL - PERFORMANCE REPORT\n")
    f.write("="*45 + "\n\n")
    f.write("Baseline: Logistic Regression\n")
    f.write(f"  Accuracy: {accuracy_score(y_test, lr_pred):.3f}\n")
    f.write(f"  ROC-AUC:  {roc_auc_score(y_test, logreg.predict_proba(X_test)[:,1]):.3f}\n\n")
    f.write("Main Model: XGBoost Classifier\n")
    f.write(f"  Accuracy:  {acc:.3f}\n")
    f.write(f"  Precision: {prec:.3f}\n")
    f.write(f"  Recall:    {rec:.3f}\n")
    f.write(f"  F1 Score:  {f1:.3f}\n")
    f.write(f"  ROC-AUC:   {auc:.3f}\n\n")
    f.write("Confusion Matrix:\n")
    f.write(str(confusion_matrix(y_test, xgb_pred)) + "\n\n")
    f.write(classification_report(y_test, xgb_pred))

# ---- SHAP explainability ----
explainer = shap.TreeExplainer(xgb)
shap_values = explainer.shap_values(X_test)

plt.figure()
shap.summary_plot(shap_values, X_test, show=False)
plt.tight_layout()
plt.savefig("shap_summary_plot.png", dpi=150)
plt.close()

plt.figure()
shap.summary_plot(shap_values, X_test, plot_type="bar", show=False)
plt.tight_layout()
plt.savefig("shap_feature_importance_bar.png", dpi=150)
plt.close()

# Force plot for a single high-risk order (saved as matplotlib fallback image)
high_risk_idx = np.argmax(xgb_proba)
plt.figure(figsize=(12, 3))
shap.force_plot(
    explainer.expected_value, shap_values[high_risk_idx, :],
    X_test.iloc[high_risk_idx, :], matplotlib=True, show=False
)
plt.tight_layout()
plt.savefig("shap_force_plot_high_risk_order.png", dpi=150)
plt.close()

# ---- High-risk products deliverable ----
X_test_out = X_test.copy()
X_test_out["Return_Risk_Score"] = xgb_proba
X_test_out["Predicted_Return"] = xgb_pred

# decode back to labels for readability
for c in cat_cols:
    X_test_out[c] = encoders[c].inverse_transform(X_test_out[c])

high_risk = X_test_out[X_test_out["Return_Risk_Score"] > 0.5].sort_values(
    "Return_Risk_Score", ascending=False
)
high_risk.to_csv("high_risk_products.csv", index=False)
print(f"\nSaved high_risk_products.csv ({len(high_risk)} high-risk orders)")

# ---- Save model + encoders for the Flask app ----
joblib.dump(xgb, "return_risk_model.pkl")
joblib.dump(encoders, "label_encoders.pkl")
joblib.dump(feature_cols, "feature_cols.pkl")
joblib.dump(explainer, "shap_explainer.pkl")

print("\nSaved model, encoders, and SHAP explainer for Flask app")
print("Saved shap_summary_plot.png, shap_feature_importance_bar.png, shap_force_plot_high_risk_order.png")
