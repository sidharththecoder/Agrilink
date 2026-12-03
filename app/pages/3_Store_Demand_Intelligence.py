"""Store Demand Intelligence — retail units-sold estimate."""
import sys
from pathlib import Path

import pandas as pd
import streamlit as st

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from app.components.ui import (  # noqa: E402
    page_header, load_csv, load_model, log_prediction, show_last_saved,
    section_header, kicker, prediction_result, caveat,
)
from src.prediction.predictor import store_product_pairs, predict_demand_any_store_product  # noqa: E402

page_header(
    "Store Demand Intelligence",
    "Estimate expected retail units sold across store locations from pricing, promotions, weather, and seasonal conditions.",
    breadcrumb=["AgriLink", "Store Demand"],
)

show_last_saved("demand", "Store demand")

mp = ROOT / "models/demand/demand.joblib"
dp = ROOT / "data/cleaned/demand/store_demand_cleaned.csv"
if not mp.exists() or not dp.exists():
    st.error("Store demand forecasting resources are currently unavailable.")
    st.stop()

with st.spinner("Loading demand records"):
    d = load_csv(str(dp))
    d["Date"] = pd.to_datetime(d.Date, errors="coerce")

obj = load_model(str(mp))
pairs = store_product_pairs(d)
med = d.median(numeric_only=True)

section_header(
    "Demand forecast",
    f"Projected average units sold across {len(pairs)} store–product combinations based on current market conditions.",
)

c1, c2 = st.columns(2, gap="large")
kicker("Forecast date & stock")
date = c1.date_input("Forecast date", value=d.Date.max().date(), key="demand_date")
inventory = c2.number_input("Inventory level (units per store)", 0, 100000, int(med["Inventory Level"]), key="demand_inventory")

c3, c4 = st.columns(2, gap="large")
ordered = c3.number_input("Units ordered", 0, 100000, int(med["Units Ordered"]), key="demand_ordered")
price = c4.number_input("Selling price", 0.0, 100000.0, float(med["Price"]), key="demand_price")

c5, c6 = st.columns(2, gap="large")
discount = c5.number_input("Discount (%)", 0.0, 100.0, float(med["Discount"]), key="demand_discount")
competitor = c6.number_input("Competitor price", 0.0, 100000.0, float(med["Competitor Pricing"]), key="demand_competitor")

c7, c8 = st.columns(2, gap="large")
holiday = c7.selectbox("Holiday / promotion", [0, 1], index=int(med["Holiday/Promotion"]), key="demand_holiday")
weather = c8.selectbox("Weather", sorted(d["Weather Condition"].dropna().unique()), key="demand_weather")

season = st.selectbox("Seasonality", sorted(d.Seasonality.dropna().unique()), key="demand_season")

st.markdown("<div style='height:4px'></div>", unsafe_allow_html=True)

if st.button("Predict units sold", type="primary", key="demand_predict"):
    base = {
        "date": pd.Timestamp(date), "stock": inventory, "ordered": ordered,
        "price": price, "discount": discount, "competitor": competitor,
        "holiday": holiday, "weather": weather, "season": season,
    }
    try:
        with st.spinner("Calculating demand forecast"):
            pred, n = predict_demand_any_store_product(obj, base, pairs)

        section_header("Forecast", "Projected average units sold across store–product pairs.")
        prediction_result(
            kicker_text="Estimated units sold",
            value=f"{pred:,.1f} units",
            subtitle=f"Average expected volume per store and product across {n} store–product pairs.",
            meta="Estimate reflects historical demand patterns under the selected pricing and seasonal conditions.",
        )
        log_prediction(
            "demand",
            {**{k: str(v) for k, v in base.items()}, "pairs": n},
            {"units_sold": pred},
        )
    except Exception as e:  # noqa: BLE001
        st.error(f"Demand forecast failed: {e}")

caveat("Demand projections are planning estimates and should be reviewed alongside store-level stock availability.")
