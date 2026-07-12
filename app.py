"""
app.py
SentinelReturn - Live Return Risk Calculator (Flask + SHAP)

Run locally with:
    python app.py
Then open http://127.0.0.1:5000 in your browser.

Requires: return_risk_model.pkl, label_encoders.pkl, feature_cols.pkl,
shap_explainer.pkl (all produced by 03_model_shap.py, keep them in the
same folder as this file).
"""

from flask import Flask, render_template, request, jsonify
import joblib
import pandas as pd
import numpy as np

app = Flask(__name__)

model = joblib.load("return_risk_model.pkl")
encoders = joblib.load("label_encoders.pkl")
feature_cols = joblib.load("feature_cols.pkl")
explainer = joblib.load("shap_explainer.pkl")

CAT_OPTIONS = {
    "Ship Mode": list(encoders["Ship Mode"].classes_),
    "Segment": list(encoders["Segment"].classes_),
    "Region": list(encoders["Region"].classes_),
    "Category": list(encoders["Category"].classes_),
    "Sub-Category": list(encoders["Sub-Category"].classes_),
}


@app.route("/")
def home():
    return render_template("index.html", options=CAT_OPTIONS)


@app.route("/predict", methods=["POST"])
def predict():
    data = request.json

    row = {
        "Ship Mode": encoders["Ship Mode"].transform([data["ship_mode"]])[0],
        "Segment": encoders["Segment"].transform([data["segment"]])[0],
        "Region": encoders["Region"].transform([data["region"]])[0],
        "Category": encoders["Category"].transform([data["category"]])[0],
        "Sub-Category": encoders["Sub-Category"].transform([data["sub_category"]])[0],
        "Sales": float(data["sales"]),
        "Quantity": int(data["quantity"]),
        "Discount": float(data["discount"]),
        "Profit": float(data["profit"]),
        "Order to Ship Days": int(data["order_to_ship_days"]),
    }

    X = pd.DataFrame([row])[feature_cols]
    proba = float(model.predict_proba(X)[0, 1])

    shap_vals = explainer.shap_values(X)[0]
    contributions = sorted(
        zip(feature_cols, shap_vals), key=lambda x: abs(x[1]), reverse=True
    )[:4]

    readable_labels = {
        "Ship Mode": data["ship_mode"], "Segment": data["segment"],
        "Region": data["region"], "Category": data["category"],
        "Sub-Category": data["sub_category"], "Sales": f"${data['sales']}",
        "Quantity": data["quantity"], "Discount": f"{float(data['discount'])*100:.0f}%",
        "Profit": f"${data['profit']}", "Order to Ship Days": data["order_to_ship_days"],
    }

    explanation = []
    for feat, val in contributions:
        direction = "increases" if val > 0 else "decreases"
        explanation.append({
            "feature": feat,
            "value": readable_labels[feat],
            "impact": round(float(val), 3),
            "direction": direction,
        })

    risk_level = "High" if proba >= 0.5 else ("Medium" if proba >= 0.3 else "Low")

    return jsonify({
        "risk_probability": round(proba * 100, 1),
        "risk_level": risk_level,
        "explanation": explanation,
    })


if __name__ == "__main__":
    app.run(debug=True)
