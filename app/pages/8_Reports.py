"""Reports — agricultural, market, and supply data summaries and CSV exports."""
import sys
from pathlib import Path

import pandas as pd
import streamlit as st

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from app.components.ui import page_header, section_header, empty_state, caveat  # noqa: E402

page_header(
    "Reports",
    "Explore and download regional crop production, mandi market pricing, and inventory summaries.",
    breadcrumb=["AgriLink", "Reports"],
)

FARMER_CSV = ROOT / "data/cleaned/farmer/crop_production_cleaned.csv"
MANDI_CSV = ROOT / "data/cleaned/mandi/mandi_prices_monthly_cleaned.csv"
DEMAND_CSV = ROOT / "data/cleaned/demand/store_demand_cleaned.csv"
INVENTORY_CSV = ROOT / "data/cleaned/inventory/inventory_cleaned.csv"


@st.cache_data(show_spinner=False)
def _crop_state_summary():
    if not FARMER_CSV.exists():
        return pd.DataFrame()
    df = pd.read_csv(FARMER_CSV, usecols=["state_name", "crop_name", "season", "area", "production"])
    df = df[df["season"].astype(str).str.casefold() != "total"]
    df["area"] = pd.to_numeric(df["area"], errors="coerce")
    df["production"] = pd.to_numeric(df["production"], errors="coerce")
    grp = (
        df.groupby("state_name", as_index=False)
        .agg(crops=("crop_name", "nunique"), total_area_ha=("area", "sum"), total_production_tonnes=("production", "sum"))
        .sort_values("total_production_tonnes", ascending=False)
    )
    grp["avg_yield_t_per_ha"] = grp.apply(
        lambda r: (r["total_production_tonnes"] / r["total_area_ha"]) if r["total_area_ha"] > 0 else 0.0,
        axis=1,
    )
    return grp


@st.cache_data(show_spinner=False)
def _mandi_commodity_summary():
    if not MANDI_CSV.exists():
        return pd.DataFrame()
    m = pd.read_csv(MANDI_CSV)
    grp = (
        m.groupby("Commodity", as_index=False)
        .agg(
            states=("State", "nunique"),
            months_recorded=("Modal_Price", "count"),
            mean_modal_price=("Modal_Price", "mean"),
            latest_year=("year", "max"),
        )
        .sort_values("months_recorded", ascending=False)
    )
    return grp


@st.cache_data(show_spinner=False)
def _demand_category_summary():
    if not DEMAND_CSV.exists():
        return pd.DataFrame()
    d = pd.read_csv(DEMAND_CSV, usecols=["Category", "Region", "Units Sold", "Price", "Inventory Level"])
    return (
        d.groupby(["Category", "Region"], as_index=False)
        .agg(
            avg_units_sold=("Units Sold", "mean"),
            avg_price=("Price", "mean"),
            avg_inventory=("Inventory Level", "mean"),
        )
        .sort_values("avg_units_sold", ascending=False)
    )


tab_farmer, tab_mandi, tab_retail = st.tabs(["Crop Production", "Mandi Markets", "Retail & Supply"])

with tab_farmer:
    section_header("State-level agricultural summary", "Cumulative production, harvested area, and average yield.")
    df_f = _crop_state_summary()
    if not df_f.empty:
        st.dataframe(df_f, use_container_width=True, hide_index=True)
        st.download_button(
            "Download state summary CSV",
            data=df_f.to_csv(index=False).encode("utf-8"),
            file_name="agrilink_state_production_summary.csv",
            mime="text/csv",
            key="dl_farmer_summary",
        )
    else:
        empty_state("No production summary", "Crop production records are currently unavailable.")

with tab_mandi:
    section_header("Commodity price summary", "Recorded states, coverage length, and mean modal price (₹/quintal).")
    df_m = _mandi_commodity_summary()
    if not df_m.empty:
        st.dataframe(df_m.head(200), use_container_width=True, hide_index=True)
        st.download_button(
            "Download commodity price summary CSV",
            data=df_m.to_csv(index=False).encode("utf-8"),
            file_name="agrilink_mandi_commodity_summary.csv",
            mime="text/csv",
            key="dl_mandi_summary",
        )
    else:
        empty_state("No market summary", "Mandi price records are currently unavailable.")

with tab_retail:
    section_header("Retail category & region summary", "Average units sold, selling price, and stock levels.")
    df_d = _demand_category_summary()
    if not df_d.empty:
        st.dataframe(df_d, use_container_width=True, hide_index=True)
        st.download_button(
            "Download retail demand summary CSV",
            data=df_d.to_csv(index=False).encode("utf-8"),
            file_name="agrilink_retail_demand_summary.csv",
            mime="text/csv",
            key="dl_retail_summary",
        )
    else:
        empty_state("No retail summary", "Retail demand records are currently unavailable.")

caveat("Exported summaries reflect historical agricultural, market, and retail records in AgriLink.")
