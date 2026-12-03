"""Mandi Price Intelligence — historical monthly modal prices + next-month estimate."""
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
from app.components.charts import line_figure  # noqa: E402

page_header(
    "Mandi Price Intelligence",
    "Explore monthly market history and forecast next month's modal price (₹/quintal) by state and commodity.",
    breadcrumb=["AgriLink", "Mandi Price Intelligence"],
)

show_last_saved("mandi", "Mandi price")

p = ROOT / "data/cleaned/mandi/mandi_prices_monthly_cleaned.csv"
mp = ROOT / "models/mandi/mandi.joblib"
if not p.exists():
    st.error("Monthly mandi price records are currently unavailable.")
    st.stop()

with st.spinner("Loading mandi history"):
    d = load_csv(str(p))

states = sorted(d.State.dropna().unique())

section_header("Market selection", "Choose a state and commodity to view price trends and next-month projections.")
kicker("Market")
c1, c2 = st.columns(2, gap="large")
state = c1.selectbox("State", states, key="mandi_state")
commodities = sorted(d.loc[d.State.eq(state), "Commodity"].dropna().unique())
commodity = c2.selectbox("Commodity", commodities, key=f"mandi_commodity_{state}")

st.markdown("<div style='height:4px'></div>", unsafe_allow_html=True)

if st.button("Analyse market", type="primary", key="mandi_analyse"):
    x = d[(d.State == state) & (d.Commodity == commodity)].sort_values(["year", "month"])
    if x.empty:
        st.warning("No price history found for this selection.")
    else:
        latest = x.iloc[-1]

        k1, k2, k3 = st.columns(3, gap="medium")
        with k1:
            st.metric("Latest recorded modal price", f"₹{latest.Modal_Price:,.2f} / quintal")
        with k2:
            st.metric("History length", f"{len(x):,} months",
                      f"{int(x.year.min())}-{int(x.month.min()):02d} → {int(latest.year)}-{int(latest.month):02d}")
        prev = x.iloc[-2] if len(x) >= 2 else None
        if prev is not None and prev.Modal_Price:
            chg = (latest.Modal_Price - prev.Modal_Price) / prev.Modal_Price * 100
            with k3:
                st.metric("Change vs previous month", f"{'+' if chg >= 0 else ''}{chg:.1f}%",
                          f"₹{prev.Modal_Price:,.2f} → ₹{latest.Modal_Price:,.2f}")
        else:
            with k3:
                st.metric("Change vs previous month", "n/a", "not enough history")

        section_header("Price history", "Monthly modal price trend in ₹/quintal.")
        chart = x.assign(
            period=x.year.astype(int).astype(str) + "-" + x.month.astype(int).astype(str).str.zfill(2)
        ).set_index("period")["Modal_Price"]
        periods = chart.index.tolist()
        st.plotly_chart(
            line_figure(periods, chart.values.tolist(), y_title="₹ / quintal", height=320, fill=True),
            use_container_width=True, config={"displayModeBar": False},
        )

        if mp.exists() and len(x) >= 2:
            next_month = int(latest.month) % 12 + 1
            next_year = int(latest.year) + (1 if int(latest.month) == 12 else 0)
            lag3 = float(x.tail(3).Modal_Price.mean())
            X = pd.DataFrame([{
                "State": state, "Commodity": commodity, "year": next_year, "month": next_month,
                "lag_1": float(latest.Modal_Price), "lag_3_mean": lag3,
            }])
            try:
                with st.spinner("Running forecast"):
                    pred = float(load_model(str(mp))["pipeline"].predict(X)[0])
                section_header("Next-month forecast", "Projected modal price from recent monthly market patterns.")
                prediction_result(
                    kicker_text=f"Estimated modal price · {next_year}-{next_month:02d}",
                    value=f"₹{pred:,.2f} / quintal",
                    subtitle=(f"Recent baseline: prior month ₹{float(latest.Modal_Price):,.2f}, "
                              f"3-month average ₹{lag3:,.2f}."),
                    meta="Market forecast derived from historical monthly mandi series.",
                )
                log_prediction("mandi", X.iloc[0].to_dict(), {"modal_price_rupees_per_quintal": pred})
            except Exception as e:  # noqa: BLE001
                st.error(f"Price forecast failed: {e}")
        elif not mp.exists():
            st.info("Price forecast engine is unavailable; showing historical prices only.")
        else:
            st.info("At least 2 months of history are needed to project next month's price.")

        section_header("Recent records", "Last 24 months for this state and commodity.")
        st.dataframe(x.tail(24), use_container_width=True, hide_index=True)

caveat("Mandi modal prices are reported in ₹/quintal and reflect historical market series for planning support.")
