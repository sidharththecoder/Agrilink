"""Inventory Intelligence — SKU-level backorder risk."""
import sys
from pathlib import Path

import pandas as pd
import streamlit as st

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from app.components.ui import (  # noqa: E402
    page_header, load_csv, load_model, log_prediction, show_last_saved,
    section_header, kicker, prediction_result, caveat, status_badge,
)

page_header(
    "Inventory Intelligence",
    "Assess SKU-level backorder risk from current stock, lead time, transit volume, and supply flags.",
    breadcrumb=["AgriLink", "Inventory"],
)

show_last_saved("inventory", "Inventory risk")

mp = ROOT / "models/inventory/inventory.joblib"
dp = ROOT / "data/cleaned/inventory/inventory_cleaned.csv"
if not mp.exists() or not dp.exists():
    st.error("Inventory risk resources are currently unavailable.")
    st.stop()

with st.spinner("Loading inventory records"):
    obj = load_model(str(mp))
    features = obj["features"]
    d = load_csv(str(dp), usecols=features)
    med = d[features].median(numeric_only=True)

flags = {"potential_issue", "deck_risk", "oe_constraint", "ppap_risk", "stop_auto_buy", "rev_stop"}

section_header(
    "Current SKU signals",
    "Enter stock, lead-time, and supply-chain indicators. Defaults reflect typical inventory levels.",
)
kicker("SKU-level features")

values = {}
cols = st.columns(3, gap="large")
for i, col in enumerate(features):
    default = float(med[col]) if col in med and pd.notna(med[col]) else 0.0
    with cols[i % 3]:
        if col in flags:
            values[col] = st.selectbox(col, [0, 1], index=int(default >= .5), key=f"inv_{col}")
        else:
            values[col] = st.number_input(col, value=default, step=1.0, format="%.3f", key=f"inv_{col}")

st.markdown("<div style='height:4px'></div>", unsafe_allow_html=True)

if st.button("Assess backorder risk", type="primary", key="inv_predict"):
    X = pd.DataFrame([values], columns=features)
    try:
        with st.spinner("Evaluating backorder risk"):
            model = obj["pipeline"]
            prob = float(model.predict_proba(X)[0, 1])
            pred = int(prob >= .5)

        section_header("Risk assessment", "Estimated probability of stock backorder.")
        a, b = st.columns([1, 1], gap="medium")
        with a:
            st.metric("Backorder probability", f"{prob:.1%}")
        with b:
            st.metric("Risk status", "High risk" if pred else "Lower risk")
            status_badge("Elevated risk" if pred else "Normal range",
                         "negative" if pred else "positive")

        st.progress(min(max(prob, 0.0), 1.0))

        prediction_result(
            kicker_text="Backorder risk",
            value=f"{prob:.1%} probability",
            subtitle=("Elevated backorder risk — consider reviewing replenishment timelines."
                      if pred else "Lower backorder risk under current stock and transit levels."),
            meta="Use alongside supplier lead-time and safety-stock checks when scheduling replenishment.",
        )
        log_prediction(
            "inventory",
            X.iloc[0].to_dict(),
            {"backorder_probability": prob, "predicted_class": pred},
        )
    except Exception as e:  # noqa: BLE001
        st.error(f"Risk assessment failed: {e}")

caveat("Backorder probability is a historical-data estimate to support human replenishment review.")
