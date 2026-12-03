"""Integrated Intelligence — cross-module planning workflows."""
import sys
from pathlib import Path

import pandas as pd
import streamlit as st

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from app.components.ui import (  # noqa: E402
    page_header, load_csv, load_model, log_prediction, show_last_saved, year_note,
    section_header, kicker, prediction_result, caveat,
)
from src.integration.farmer_mandi import CROP_ALIASES, STATE_ALIASES  # noqa: E402
from src.prediction.predictor import (  # noqa: E402
    yield_trend_factor,
    predict_farmer_production, forecast_next_mandi_price, indicative_gross_value,
    predict_demand_any_store_product, store_product_pairs, predict_backorder_probability, stock_gap,
)

page_header(
    "Integrated Intelligence",
    "Connect crop production with mandi pricing, and retail store demand with inventory replenishment planning.",
    breadcrumb=["AgriLink", "Integrated Intelligence"],
)

show_last_saved("integrated_farmer_mandi", "Farmer + Mandi")
show_last_saved("store_inventory_integrated", "Store + Inventory")

FARMER_CLEAN = ROOT / "data/cleaned/farmer/crop_production_cleaned.csv"
MANDI_CLEAN = ROOT / "data/cleaned/mandi/mandi_prices_monthly_cleaned.csv"
DEMAND_CLEAN = ROOT / "data/cleaned/demand/store_demand_cleaned.csv"
INVENTORY_CLEAN = ROOT / "data/cleaned/inventory/inventory_cleaned.csv"
FARMER_MODEL = ROOT / "models/farmer/farmer.joblib"
MANDI_MODEL = ROOT / "models/mandi/mandi.joblib"
DEMAND_MODEL = ROOT / "models/demand/demand.joblib"
INVENTORY_MODEL = ROOT / "models/inventory/inventory.joblib"


def render_farmer_mandi():
    section_header(
        "Farmer + Mandi Value Estimator",
        "Combine projected harvest volume (tonnes) with projected mandi modal price (₹/quintal).",
        kicker_text="Crop production × market price",
    )

    if not all(p.exists() for p in [FARMER_CLEAN, MANDI_CLEAN, FARMER_MODEL, MANDI_MODEL]):
        st.error("Farmer or mandi forecasting resources are currently unavailable.")
        return

    f = load_csv(str(FARMER_CLEAN), usecols=["year", "state_name", "district_name",
                                             "crop_name", "season", "area", "production"])
    f["year_start"] = pd.to_numeric(f["year"].astype(str).str.extract(r"(\d{4})")[0], errors="coerce")
    f = f.dropna(subset=["year_start"])
    f["year_start"] = f["year_start"].astype(int)
    f = f[f["season"].astype(str).str.casefold() != "total"]
    m = load_csv(str(MANDI_CLEAN))

    kicker("Farmer inputs")
    states = sorted(f["state_name"].dropna().unique())
    c1, c2 = st.columns(2, gap="large")
    state = c1.selectbox("Farmer state", states, key="integrated_state")
    districts = sorted(f.loc[f["state_name"].eq(state), "district_name"].dropna().unique())
    district = c2.selectbox("District", districts, key=f"integrated_district_{state}")

    crops = sorted(f["crop_name"].dropna().unique())
    seasons = sorted(x for x in f["season"].dropna().unique() if str(x).casefold() != "total")
    c3, c4 = st.columns(2, gap="large")
    crop = c3.selectbox("Crop", crops, key="integrated_crop")
    season = c4.selectbox("Season", seasons, key="integrated_season")

    c5, c6 = st.columns(2, gap="large")
    year = c5.number_input("Prediction year", min_value=1900, max_value=2100, value=2027, step=1,
                           key="integrated_year", help="Type a year, then press Enter or click outside the box.")
    note = year_note(int(year))
    area = c6.number_input("Cultivated area (hectares)", min_value=0.0, value=100.0,
                           step=10.0, key="integrated_area", help="Type a number, then press Enter or click outside the box.")
    if note:
        st.caption(note)

    kicker("Market forecast")
    mandi_states = sorted(m["State"].dropna().unique())
    guessed_state = STATE_ALIASES.get(state.strip().casefold(), state)
    default_state = guessed_state if guessed_state in mandi_states else mandi_states[0]
    mc1, mc2 = st.columns(2, gap="large")
    mandi_state = mc1.selectbox("Mandi state", mandi_states,
                                index=mandi_states.index(default_state), key="integrated_mandi_state")
    commodities = sorted(m.loc[m["State"].eq(mandi_state), "Commodity"].dropna().unique())
    suggested = CROP_ALIASES.get(crop.strip().casefold(), crop)
    commodity = mc2.selectbox("Commodity", commodities,
                              index=commodities.index(suggested) if suggested in commodities else 0,
                              key=f"integrated_commodity_{mandi_state}")

    st.markdown("<div style='height:4px'></div>", unsafe_allow_html=True)

    if st.button("Run farmer + mandi prediction", type="primary", key="btn_farmer_mandi"):
        try:
            with st.spinner("Running integrated forecast"):
                production_base = predict_farmer_production(
                    load_model(str(FARMER_MODEL)), year_start=year, state_name=state,
                    district_name=district, crop_name=crop, season=season, area=area)
                year_factor, _ = yield_trend_factor(f, state, district, crop, season, int(year))
                production = production_base * year_factor
                forecast = forecast_next_mandi_price(load_model(str(MANDI_MODEL)), m, mandi_state, commodity)
            if forecast is None:
                st.warning("No price history for this state and commodity.")
                return
            price = forecast["price"]
            gross = indicative_gross_value(production, price)

            section_header("Integrated output", "Estimated production × projected price → indicative gross value.")
            a, b, c = st.columns(3, gap="medium")
            with a:
                st.metric("Predicted production", f"{production:,.1f} tonnes")
            with b:
                st.metric("Next-month modal price", f"₹{price:,.2f}/quintal")
            with c:
                st.metric("Indicative gross value", f"₹{gross:,.0f}")

            prediction_result(
                kicker_text="Indicative gross value",
                value=f"₹{gross:,.0f}",
                subtitle=(f"{production:,.1f} t × 10 quintals/tonne × ₹{price:,.2f}/quintal · "
                          f"Forecast period {forecast['year']}-{forecast['month']:02d}."),
                meta="Indicative gross value excludes cultivation, transport, and storage costs.",
            )
            log_prediction(
                "integrated_farmer_mandi",
                {"state": state, "district": district, "crop": crop, "season": season,
                 "year": year, "area": area, "mandi_state": mandi_state, "commodity": commodity},
                {"production_tonnes": production, "next_month_modal_price": price,
                 "indicative_gross_value": gross},
            )
        except Exception as e:  # noqa: BLE001
            st.error(f"Farmer + mandi estimate failed: {e}")


def render_store_inventory():
    section_header(
        "Store Demand + Inventory Planner",
        "Compare projected retail demand against current stock and units on order alongside backorder risk.",
        kicker_text="Demand × stock × risk",
    )

    if not all(p.exists() for p in [DEMAND_CLEAN, INVENTORY_CLEAN, DEMAND_MODEL, INVENTORY_MODEL]):
        st.error("Store demand or inventory resources are currently unavailable.")
        return

    d = load_csv(str(DEMAND_CLEAN))
    d["Date"] = pd.to_datetime(d["Date"], errors="coerce")
    dmodel = load_model(str(DEMAND_MODEL))
    imodel = load_model(str(INVENTORY_MODEL))
    feats = imodel["features"]
    inv = load_csv(str(INVENTORY_CLEAN), usecols=feats)
    med = inv[feats].median(numeric_only=True)

    kicker("01 / Demand forecast")
    st.caption("Projected demand averages across all active store and product pairs for the selected market conditions.")
    pairs = store_product_pairs(d)
    med_d = d.median(numeric_only=True)

    c3, c4, c5 = st.columns(3, gap="medium")
    latest_date = d["Date"].max()
    date = c3.date_input("Forecast date",
                         value=latest_date.date() if pd.notna(latest_date) else pd.Timestamp.today().date(),
                         key="si_date")
    price = c4.number_input("Selling price", min_value=0.0, value=float(med_d["Price"]), key="si_price")
    discount = c5.number_input("Discount (%)", 0.0, 100.0, float(med_d["Discount"]), key="si_discount")

    c6, c7, c8 = st.columns(3, gap="medium")
    stock = c6.number_input("Current store stock (units per store)", 0, 1000000, int(med_d["Inventory Level"]), key="si_stock")
    ordered = c7.number_input("Units already ordered", 0, 1000000, int(med_d["Units Ordered"]), key="si_ordered")
    competitor = c8.number_input("Competitor price", 0.0, 1000000.0,
                                 float(med_d["Competitor Pricing"]), key="si_competitor")

    c9, c10 = st.columns(2, gap="medium")
    holiday = c9.selectbox("Holiday / promotion", [0, 1], index=int(med_d["Holiday/Promotion"]), key="si_holiday")
    weather = c10.selectbox("Weather", sorted(d["Weather Condition"].dropna().unique()), key="si_weather")
    season = st.selectbox("Seasonality", sorted(d["Seasonality"].dropna().unique()), key="si_season")

    kicker("02 / Inventory risk signals")
    st.caption("Adjust supply-chain signals for the SKU being reviewed.")
    values = {}
    flags = {"potential_issue", "deck_risk", "oe_constraint", "ppap_risk", "stop_auto_buy", "rev_stop"}
    with st.expander("Inventory signal inputs", expanded=False):
        cols = st.columns(3)
        for n, f_ in enumerate(feats):
            default = float(med[f_]) if f_ in med and pd.notna(med[f_]) else 0.0
            with cols[n % 3]:
                if f_ in flags:
                    values[f_] = st.selectbox(f_, [0, 1], index=int(default >= .5), key="si_" + f_)
                else:
                    values[f_] = st.number_input(f_, min_value=0.0, value=max(0.0, default),
                                                 step=1.0, key="si_" + f_)
        values["national_inv"] = float(stock)

    st.markdown("<div style='height:4px'></div>", unsafe_allow_html=True)

    if st.button("Generate store + inventory recommendation", type="primary", key="btn_store_inventory"):
        try:
            with st.spinner("Running integrated assessment"):
                demand, _n_pairs = predict_demand_any_store_product(dmodel, {
                    "date": pd.Timestamp(date), "stock": stock, "ordered": ordered,
                    "price": price, "discount": discount, "competitor": competitor,
                    "holiday": holiday, "weather": weather, "season": season,
                }, pairs)
                prob = predict_backorder_probability(imodel, values)
                available, gap = stock_gap(demand, stock, ordered)

            section_header("Recommendation", "Forecast demand, backorder risk, and estimated stock gap.")
            a, b, c = st.columns(3, gap="medium")
            with a:
                st.metric("Forecast demand", f"{demand:,.1f} units")
            with b:
                st.metric("Backorder risk", f"{prob:.1%}")
            with c:
                st.metric("Estimated stock gap", f"{gap:,.1f} units")

            if prob >= .5 or gap > 0:
                st.warning("Replenishment attention required")
                st.markdown(f"**Suggested minimum replenishment:** {int(round(gap))} units to cover "
                            "the forecast gap, before adding any safety stock.")
            else:
                st.success("Stock looks adequate for projected demand")

            prediction_result(
                kicker_text="Stock-gap planning summary",
                value=f"{gap:,.1f} units gap",
                subtitle=f"Available now + on order: {available:,.1f} units · Forecast demand: {demand:,.1f} units.",
                meta="Planning estimate only; adjust for supplier lead time and safety stock.",
            )
            log_prediction(
                "store_inventory_integrated",
                {"stock": stock, "ordered": ordered, "price": price, "discount": discount,
                 "holiday": holiday, "weather": weather, "season": season},
                {"forecast_demand": demand, "backorder_probability": prob, "stock_gap_units": gap},
            )
        except Exception as e:  # noqa: BLE001
            st.error(f"Store + inventory assessment failed: {e}")


tab_fm, tab_si = st.tabs(["Farmer + Mandi", "Store Demand + Inventory"])
with tab_fm:
    render_farmer_mandi()
with tab_si:
    render_store_inventory()

caveat("Integrated outputs provide transparent planning estimates for human decision-making.")
