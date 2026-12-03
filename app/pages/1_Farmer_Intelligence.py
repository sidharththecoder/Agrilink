"""Farmer Intelligence — crop production estimator."""
import sys
from pathlib import Path

import pandas as pd
import streamlit as st

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from app.components.ui import (  # noqa: E402
    page_header, load_csv, load_model, log_prediction, show_last_saved,
    year_note, section_header, kicker, prediction_result, caveat,
)
from src.prediction.predictor import yield_trend_factor  # noqa: E402

page_header(
    "Farmer Intelligence",
    "Estimate regional crop production in tonnes by state, district, crop, season, and cultivated area.",
    breadcrumb=["AgriLink", "Farmer Intelligence"],
)

show_last_saved("farmer", "Farmer production")

modelp = ROOT / "models/farmer/farmer.joblib"
datap = ROOT / "data/cleaned/farmer/crop_production_cleaned.csv"
if not modelp.exists() or not datap.exists():
    st.error("Farmer forecasting resources are currently unavailable.")
    st.stop()

with st.spinner("Loading agricultural records"):
    data = load_csv(str(datap), usecols=["year", "state_name", "district_name", "crop_name", "season", "area", "production"])

data["year_start"] = pd.to_numeric(data["year"].astype(str).str.extract(r"(\d{4})")[0], errors="coerce")
data = data.dropna(subset=["year_start"])
data["year_start"] = data["year_start"].astype(int)

obj = load_model(str(modelp))

section_header("Production estimator", "Select region, crop, season, and cultivation details.")
kicker("Crop & location")

c1, c2 = st.columns(2, gap="large")
states = sorted(data.state_name.dropna().unique().tolist())
state = c1.selectbox("State / Union Territory", states, key="farmer_state")
districts = sorted(data.loc[data.state_name.eq(state), "district_name"].dropna().astype(str).unique().tolist())
if not districts:
    st.warning("No district records are available for this state.")
    st.stop()
district = c2.selectbox("District", districts, key=f"farmer_district_{state}")

crops = sorted(data.crop_name.dropna().astype(str).unique().tolist())
seasons = sorted(x for x in data.season.dropna().astype(str).unique().tolist() if x.casefold() != "total")
c3, c4 = st.columns(2, gap="large")
crop = c3.selectbox("Crop", crops, key="farmer_crop")
season = c4.selectbox("Season", seasons, key="farmer_season")

kicker("Year & area")
c5, c6 = st.columns(2, gap="large")
year = c5.number_input("Prediction year", min_value=1900, max_value=2100, value=2027, step=1,
                       key="farmer_year", help="Type a year, then press Enter or click outside the box.")
note = year_note(int(year))
area = c6.number_input("Cultivated area (hectares)", min_value=0.0, value=100.0, step=10.0,
                       key="farmer_area", help="Type a number, then press Enter or click outside the box.")
if note:
    st.caption(note)

st.markdown("<div style='height:4px'></div>", unsafe_allow_html=True)

if st.button("Estimate production", type="primary", key="farmer_predict", use_container_width=False):
    X = pd.DataFrame([{
        "year_start": year, "state_name": state, "district_name": district,
        "crop_name": crop, "season": season, "area": area,
    }])
    try:
        with st.spinner("Calculating estimate"):
            base = float(obj["pipeline"].predict(X)[0])
            factor, why = yield_trend_factor(data, state, district, crop, season, int(year))
            pred = base * factor

        section_header("Production estimate", "Projected harvest volume based on regional crop history.")
        prediction_result(
            kicker_text="Estimated crop production",
            value=f"{pred:,.2f} tonnes",
            subtitle=(f"Baseline level: {base:,.2f} t × regional trend factor {factor:.3f} ({why})."),
            meta="Estimate reflects historical regional output and is intended for planning support.",
        )
        log_prediction(
            "farmer",
            {**X.iloc[0].to_dict(), "model_estimate_2022_level": base},
            {"production_tonnes": pred},
        )
    except Exception as e:  # noqa: BLE001
        st.error(f"Production estimate could not be completed: {e}")

caveat("Estimates are derived from historical crop records (2001–2022) and provide planning guidance rather than guaranteed harvest yields.")
