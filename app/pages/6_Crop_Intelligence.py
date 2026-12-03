"""Crop Intelligence — crop-level production & yield analytics."""
import sys
from pathlib import Path

import pandas as pd
import streamlit as st

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from app.components.ui import (  # noqa: E402
    page_header, load_csv, section_header, kicker, metric_card, caveat, empty_state,
)
from app.components.charts import line_figure, bar_figure  # noqa: E402

page_header(
    "Crop Intelligence",
    "Explore historical crop production, harvested area, and regional yield across Indian states.",
    breadcrumb=["AgriLink", "Crop Intelligence"],
)

FARMER_CSV = ROOT / "data/cleaned/farmer/crop_production_cleaned.csv"
if not FARMER_CSV.exists():
    st.error("Crop production records are currently unavailable.")
    st.stop()

with st.spinner("Loading crop records"):
    df = load_csv(str(FARMER_CSV),
                  usecols=["year", "state_name", "district_name", "crop_name", "season", "area", "production", "yield"])

df["year_start"] = pd.to_numeric(df["year"].astype(str).str.extract(r"(\d{4})")[0], errors="coerce")
df = df.dropna(subset=["year_start"])
df["year_start"] = df["year_start"].astype(int)
df["area"] = pd.to_numeric(df["area"], errors="coerce")
df["production"] = pd.to_numeric(df["production"], errors="coerce")
df = df[df["season"].astype(str).str.casefold() != "total"]

crops = sorted(df["crop_name"].dropna().astype(str).unique().tolist())
if not crops:
    st.error("No crop records found.")
    st.stop()

section_header("Select crop", "Filter historical agricultural records by crop, state, and season.")

c1, c2, c3 = st.columns([2, 1, 1], gap="large")
kicker("Crop")
crop = c1.selectbox("Crop", crops, key="ci_crop")
states_all = sorted(df["state_name"].dropna().astype(str).unique().tolist())
state_filter = c2.selectbox("State", ["All states"] + states_all, key="ci_state")
seasons = sorted(s for s in df["season"].dropna().astype(str).unique().tolist() if s.casefold() != "total")
season_filter = c3.selectbox("Season", ["All seasons"] + seasons, key="ci_season")

view = df[df["crop_name"].astype(str) == crop].copy()
if state_filter != "All states":
    view = view[view["state_name"].astype(str) == state_filter]
if season_filter != "All seasons":
    view = view[view["season"].astype(str) == season_filter]

if view.empty:
    empty_state("No records", "No production rows for this combination. Try a different state or season.")
    st.stop()

total_production = float(view["production"].sum(skipna=True))
total_area = float(view["area"].sum(skipna=True))
yield_tha = (total_production / total_area) if total_area > 0 else 0.0
years = sorted(view["year_start"].unique().tolist())
n_states = int(view["state_name"].nunique())

section_header("Summary", f"{crop} · {len(view):,} records · {years[0]}–{years[-1]}")
k1, k2, k3, k4 = st.columns(4, gap="medium")
with k1:
    metric_card("Total production", f"{total_production:,.0f} t", "selected filters")
with k2:
    metric_card("Area harvested", f"{total_area:,.0f} ha", "selected filters")
with k3:
    metric_card("Average yield", f"{yield_tha:.2f} t/ha", "production / harvested area")
with k4:
    metric_card("States", f"{n_states}", f"{len(years)} agricultural years")

by_year = view.groupby("year_start").agg(production=("production", "sum"), area=("area", "sum")).reset_index().sort_values("year_start")
by_year["yield"] = by_year.apply(lambda r: (r["production"] / r["area"]) if r["area"] > 0 else 0.0, axis=1)

left, right = st.columns(2, gap="large")
with left:
    with st.container(border=True):
        st.markdown(f"<div class='al-section-title'>Production trend</div><div class='al-section-sub'>{crop}, tonnes per year</div>",
                    unsafe_allow_html=True)
        st.plotly_chart(line_figure(by_year["year_start"].tolist(), by_year["production"].tolist(),
                                    y_title="tonnes", height=300, fill=True),
                        use_container_width=True, config={"displayModeBar": False})
with right:
    with st.container(border=True):
        st.markdown(f"<div class='al-section-title'>Yield trend</div><div class='al-section-sub'>{crop}, t/ha per year</div>",
                    unsafe_allow_html=True)
        st.plotly_chart(line_figure(by_year["year_start"].tolist(), by_year["yield"].round(3).tolist(),
                                    y_title="t/ha", height=300),
                        use_container_width=True, config={"displayModeBar": False})

section_header("Top states", f"{crop}: total production by state.")
top_states = (view.groupby("state_name")["production"].sum().sort_values(ascending=False).head(10))
if not top_states.empty:
    st.plotly_chart(bar_figure(top_states.index.tolist(), top_states.values.tolist(),
                               horizontal=True, height=320, accent_index=0, x_title="tonnes"),
                    use_container_width=True, config={"displayModeBar": False})

section_header("Historical records", "Most recent entries first.")
show = view.sort_values(["year_start"], ascending=False).head(200)
st.dataframe(
    show[["year", "state_name", "district_name", "crop_name", "season", "area", "production", "yield"]],
    use_container_width=True, hide_index=True,
)

caveat("Historical crop analytics for planning support. Use Farmer Intelligence to generate forward production estimates.")
