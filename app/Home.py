"""AgriLink Dashboard.

Main product dashboard presenting agricultural production, mandi pricing,
retail demand, and inventory indicators from project datasets, plus recent
forecasts and actionable planning insights.
"""
import sys
from pathlib import Path

import pandas as pd
import streamlit as st

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from app.components.ui import (  # noqa: E402
    page_header, dashboard_hero, metric_card, section_header, empty_state, caveat,
    recent_predictions,
)
from app.components.charts import line_figure, bar_figure  # noqa: E402

st.set_page_config(
    page_title="AgriLink · Dashboard",
    page_icon=":material/eco:",
    layout="wide",
    initial_sidebar_state="collapsed",
    menu_items={},
)

FARMER_CSV = ROOT / "data/cleaned/farmer/crop_production_cleaned.csv"
MANDI_CSV = ROOT / "data/cleaned/mandi/mandi_prices_monthly_cleaned.csv"
DEMAND_CSV = ROOT / "data/cleaned/demand/store_demand_cleaned.csv"
INVENTORY_CSV = ROOT / "data/cleaned/inventory/inventory_cleaned.csv"


def _num(x, default=0.0):
    try:
        if x is None or (isinstance(x, float) and pd.isna(x)):
            return default
        return float(x)
    except (TypeError, ValueError):
        return default


def _fmt_int(x):
    return f"{_num(x):,.0f}"


def _fmt_compact(x):
    x = _num(x)
    ax = abs(x)
    if ax >= 1_000_000_000:
        return f"{x/1_000_000_000:.2f}B"
    if ax >= 1_000_000:
        return f"{x/1_000_000:.2f}M"
    if ax >= 1_000:
        return f"{x/1_000:.1f}K"
    return f"{x:,.0f}"


@st.cache_data(show_spinner=False)
def _load_farmer():
    if not FARMER_CSV.exists():
        return pd.DataFrame()
    df = pd.read_csv(
        FARMER_CSV,
        usecols=["year", "state_name", "district_name", "crop_name", "season", "area", "production"],
    )
    df["year_start"] = pd.to_numeric(df["year"].astype(str).str.extract(r"(\d{4})")[0], errors="coerce")
    df = df.dropna(subset=["year_start"])
    df["year_start"] = df["year_start"].astype(int)
    df["area"] = pd.to_numeric(df["area"], errors="coerce")
    df["production"] = pd.to_numeric(df["production"], errors="coerce")
    return df


@st.cache_data(show_spinner=False)
def _load_mandi():
    if not MANDI_CSV.exists():
        return pd.DataFrame()
    return pd.read_csv(MANDI_CSV)


@st.cache_data(show_spinner=False)
def _load_demand():
    if not DEMAND_CSV.exists():
        return pd.DataFrame()
    d = pd.read_csv(DEMAND_CSV)
    d["Date"] = pd.to_datetime(d["Date"], errors="coerce")
    return d


@st.cache_data(show_spinner=False)
def _load_inventory():
    if not INVENTORY_CSV.exists():
        return pd.DataFrame()
    return pd.read_csv(INVENTORY_CSV)


# --------------------------------------------------------------------------
# Top bar + Antigravity-style centered hero with agriculture logo
# --------------------------------------------------------------------------
page_header(
    "Dashboard",
    "Agricultural production, mandi pricing, retail demand, and inventory intelligence.",
    breadcrumb=["AgriLink", "Dashboard"],
    show_heading=False,
)

dashboard_hero(
    headline="Smarter agricultural decisions from field to market",
    subtitle=(
        "Forecast regional crop production, track mandi price movements, "
        "plan retail demand, and manage supply-chain inventory in one unified workspace."
    ),
    pill_text="Field Production · Mandi Markets · Retail Demand · Inventory",
)

# --------------------------------------------------------------------------
# Load data
# --------------------------------------------------------------------------
farmer = _load_farmer()
mandi = _load_mandi()
demand = _load_demand()
inventory = _load_inventory()

farmer_non_total = farmer[farmer["season"].astype(str).str.casefold() != "total"] if not farmer.empty else farmer

# --------------------------------------------------------------------------
# KPI row
# --------------------------------------------------------------------------
n_states = int(farmer["state_name"].nunique()) if not farmer.empty else 0
n_districts = int(farmer["district_name"].nunique()) if not farmer.empty else 0
n_crops = int(farmer["crop_name"].nunique()) if not farmer.empty else 0

if not farmer_non_total.empty:
    by_year = farmer_non_total.groupby("year_start")["production"].sum().sort_index()
    latest_year = int(by_year.index.max())
    latest_production = _num(by_year.loc[latest_year])
    prev_production = _num(by_year.loc[latest_year - 1]) if (latest_year - 1) in by_year.index else None
else:
    latest_year, latest_production, prev_production, by_year = 0, 0.0, None, pd.Series(dtype=float)

prod_delta = None
if prev_production:
    prod_delta = (latest_production - prev_production) / prev_production * 100
    prod_sub = f"{'+' if prod_delta >= 0 else ''}{prod_delta:.1f}% vs previous year"
else:
    prod_sub = "annual recorded output"

if not mandi.empty:
    mm = mandi.dropna(subset=["year", "month"]).copy()
    mm["year"] = mm["year"].astype(int)
    mm["month"] = mm["month"].astype(int)
    mm = mm.sort_values(["year", "month"])
    latest_period = mm.iloc[-1]
    latest_y, latest_mo = int(latest_period["year"]), int(latest_period["month"])
    latest_mandi_month = f"{latest_y}-{latest_mo:02d}"
    monthly_mean = mm.groupby(["year", "month"])["Modal_Price"].mean().reset_index().sort_values(["year", "month"])
    latest_price_mean = _num(monthly_mean.iloc[-1]["Modal_Price"]) if not monthly_mean.empty else 0.0
    n_mandi_states = int(mandi["State"].nunique())
    n_commodities = int(mandi["Commodity"].nunique())
else:
    latest_mandi_month, latest_price_mean, n_mandi_states, n_commodities = "n/a", 0.0, 0, 0
    monthly_mean = pd.DataFrame(columns=["year", "month", "Modal_Price"])

if not demand.empty:
    avg_units = _num(demand["Units Sold"].mean())
    n_pairs = int(demand[["Store ID", "Product ID"]].drop_duplicates().shape[0])
    n_stores = int(demand["Store ID"].nunique())
    d = demand.dropna(subset=["Date"]).copy()
    d["period"] = d["Date"].dt.to_period("M").astype(str)
    demand_monthly = d.groupby("period")["Units Sold"].mean().reset_index().sort_values("period")
else:
    avg_units = 0.0
    n_pairs = n_stores = 0
    demand_monthly = pd.DataFrame(columns=["period", "Units Sold"])

if not inventory.empty and "went_on_backorder" in inventory.columns:
    bo = pd.to_numeric(inventory["went_on_backorder"], errors="coerce")
    backorder_rate = _num(bo.mean()) * 100
    n_skus = int(len(inventory))
    n_flagged = int((bo == 1).sum())
else:
    backorder_rate = 0.0
    n_skus = n_flagged = 0

section_header(
    "At a glance",
    "Key production, market pricing, retail demand, and inventory indicators.",
)

c1, c2, c3, c4 = st.columns(4, gap="medium")
with c1:
    metric_card(
        f"Production · {latest_year}" if latest_year else "Production",
        f"{_fmt_compact(latest_production)} t",
        prod_sub,
    )
with c2:
    metric_card(
        "Mandi · latest month",
        f"₹{_num(latest_price_mean):,.0f}",
        f"mean modal price / quintal · {latest_mandi_month}",
    )
with c3:
    metric_card(
        "Store demand · avg",
        f"{avg_units:,.0f}",
        f"units sold · {n_pairs} store-product pairs",
    )
with c4:
    metric_card(
        "Inventory · backorder rate",
        f"{backorder_rate:.1f}%",
        f"{n_flagged:,} of {n_skus:,} SKUs",
        tone="negative" if backorder_rate >= 10 else "default",
    )

c5, c6, c7, c8 = st.columns(4, gap="medium")
with c5:
    metric_card("States & territories", f"{n_states}", f"{n_mandi_states} tracked in mandi markets")
with c6:
    metric_card("Districts covered", _fmt_int(n_districts), "regional crop coverage")
with c7:
    metric_card("Crops covered", _fmt_int(n_crops), f"{n_commodities} mandi commodities")
with c8:
    metric_card("Retail stores", _fmt_int(n_stores), "active retail locations")

# --------------------------------------------------------------------------
# Trends
# --------------------------------------------------------------------------
section_header("Price & production trends", "Historical trajectories across harvest, mandi, and retail demand.")

left, right = st.columns(2, gap="large")

with left:
    with st.container(border=True):
        st.markdown("<div class='al-section-title'>Crop production by year</div>"
                    "<div class='al-section-sub'>Total tonnes per agricultural year</div>",
                    unsafe_allow_html=True)
        if not by_year.empty:
            st.plotly_chart(
                line_figure(by_year.index.astype(int).tolist(), by_year.values.tolist(),
                            y_title="tonnes", height=300, fill=True),
                use_container_width=True, config={"displayModeBar": False},
            )
        else:
            empty_state("No production data", "Production records are currently unavailable.")

with right:
    with st.container(border=True):
        st.markdown("<div class='al-section-title'>Mandi modal price</div>"
                    "<div class='al-section-sub'>Monthly mean modal price across markets, ₹/quintal</div>",
                    unsafe_allow_html=True)
        if not monthly_mean.empty:
            labels = [f"{int(r.year)}-{int(r.month):02d}" for r in monthly_mean.itertuples()]
            st.plotly_chart(
                line_figure(labels, monthly_mean["Modal_Price"].tolist(),
                            y_title="₹ / quintal", height=300),
                use_container_width=True, config={"displayModeBar": False},
            )
        else:
            empty_state("No mandi data", "Mandi price records are currently unavailable.")

left2, right2 = st.columns([2, 1], gap="large")

with left2:
    with st.container(border=True):
        st.markdown("<div class='al-section-title'>Store demand</div>"
                    "<div class='al-section-sub'>Average retail units sold per month</div>",
                    unsafe_allow_html=True)
        if not demand_monthly.empty:
            st.plotly_chart(
                line_figure(demand_monthly["period"].tolist(), demand_monthly["Units Sold"].tolist(),
                            y_title="avg units sold", height=300),
                use_container_width=True, config={"displayModeBar": False},
            )
        else:
            empty_state("No demand data", "Retail demand records are currently unavailable.")

with right2:
    with st.container(border=True):
        st.markdown("<div class='al-section-title'>Top crops by production</div>"
                    "<div class='al-section-sub'>Leading crops in the latest recorded year</div>",
                    unsafe_allow_html=True)
        if not farmer_non_total.empty and latest_year:
            latest = farmer_non_total[farmer_non_total["year_start"] == latest_year]
            top = (latest.groupby("crop_name")["production"].sum().sort_values(ascending=False).head(8))
            if not top.empty:
                st.plotly_chart(
                    bar_figure(top.index.tolist(), top.values.tolist(), horizontal=True, height=300,
                               accent_index=0, x_title="tonnes"),
                    use_container_width=True, config={"displayModeBar": False},
                )
            else:
                empty_state("No crop data", "No production rows for the latest year.")
        else:
            empty_state("No crop data", "Production records are currently unavailable.")

# --------------------------------------------------------------------------
# Recent forecasts
# --------------------------------------------------------------------------
section_header(
    "Recent forecasts",
    "Your latest forecasts and risk assessments from this workspace.",
)
recents = recent_predictions(8)
if recents:
    rows = []
    for r in recents:
        outs = r.get("outputs", {})
        summary = ", ".join(
            f"{k.replace('_', ' ')}: {v:,.2f}" if isinstance(v, (int, float)) else f"{k}: {v}"
            for k, v in list(outs.items())[:3]
        )
        rows.append({
            "Workspace": r.get("module_name", ""),
            "When": r.get("created_at", ""),
            "Result": summary,
        })
    st.dataframe(pd.DataFrame(rows), use_container_width=True, hide_index=True)
else:
    empty_state(
        "No forecasts yet",
        "Run an estimate in Farmer, Mandi, Demand, Inventory, or Integrated Intelligence to see your results here.",
    )

# --------------------------------------------------------------------------
# Operational insights
# --------------------------------------------------------------------------
section_header("Supply & market insights", "Signals drawn from current agricultural, pricing, and inventory records.")

insights = []
if backorder_rate >= 10:
    insights.append(("warning",
                     f"Backorder rate stands at {backorder_rate:.1f}% across tracked SKUs — "
                     "review high-risk items in Inventory Intelligence."))
if prod_delta is not None and prod_delta < -5:
    insights.append(("warning",
                     f"Total recorded production declined {abs(prod_delta):.1f}% year-over-year in {latest_year}."))
elif prod_delta is not None and prod_delta > 0:
    insights.append(("positive",
                     f"Total recorded production increased {prod_delta:.1f}% year-over-year in {latest_year}."))
insights.append(("info",
                 f"Mandi pricing covers monthly records through {latest_mandi_month}; pair regional output with "
                 "projected prices in Integrated Intelligence for gross-value planning."))
insights.append(("info",
                 "Use Store Demand and Inventory risk together in Integrated Intelligence to estimate stock gaps before reordering."))

for tone, text in insights:
    dot = {"warning": "al-dot-warn", "info": "al-dot", "positive": "al-dot-pos"}.get(tone, "al-dot")
    st.markdown(
        f"<div class='al-insight'><span class='al-dot {dot}'></span><span>{text}</span></div>",
        unsafe_allow_html=True,
    )

caveat("Forecasts and indicators are estimates based on historical records for planning support.")
