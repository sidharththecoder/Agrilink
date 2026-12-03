"""Workspaces — AgriLink platform directory and field-to-market coverage."""
import sys
from pathlib import Path

import pandas as pd
import streamlit as st

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from app.components.ui import page_header, section_header, metric_card, caveat  # noqa: E402

page_header(
    "Workspaces",
    "Navigate across AgriLink's field, market, retail, inventory, and integrated decision tools.",
    breadcrumb=["AgriLink", "Workspaces"],
)

FARMER_CSV = ROOT / "data/cleaned/farmer/crop_production_cleaned.csv"
MANDI_CSV = ROOT / "data/cleaned/mandi/mandi_prices_monthly_cleaned.csv"
DEMAND_CSV = ROOT / "data/cleaned/demand/store_demand_cleaned.csv"
INVENTORY_CSV = ROOT / "data/cleaned/inventory/inventory_cleaned.csv"


@st.cache_data(show_spinner=False)
def _coverage_stats():
    stats = {"states": 0, "crops": 0, "commodities": 0, "skus": 0}
    if FARMER_CSV.exists():
        f = pd.read_csv(FARMER_CSV, usecols=["state_name", "crop_name"])
        stats["states"] = int(f["state_name"].nunique())
        stats["crops"] = int(f["crop_name"].nunique())
    if MANDI_CSV.exists():
        m = pd.read_csv(MANDI_CSV, usecols=["Commodity"])
        stats["commodities"] = int(m["Commodity"].nunique())
    if INVENTORY_CSV.exists():
        inv = pd.read_csv(INVENTORY_CSV, usecols=["went_on_backorder"])
        stats["skus"] = int(len(inv))
    return stats


stats = _coverage_stats()

section_header("Platform coverage", "Breadth of agricultural, market, and supply records available across workspaces.")
c1, c2, c3, c4 = st.columns(4, gap="medium")
with c1:
    metric_card("States & territories", f"{stats['states']:,}", "regional agricultural records")
with c2:
    metric_card("Crops tracked", f"{stats['crops']:,}", "district & seasonal records")
with c3:
    metric_card("Mandi commodities", f"{stats['commodities']:,}", "monthly market price series")
with c4:
    metric_card("Supply-chain SKUs", f"{stats['skus']:,}", "inventory risk profiles")

section_header("Intelligence workspaces", "Select any module to run forecasts or inspect market trends.")
sections = [
    ("01", "Farmer Intelligence", "Estimate regional crop production in tonnes by district, crop, season, and area.",
     "pages/1_Farmer_Intelligence.py"),
    ("02", "Mandi Price Intelligence", "Explore historical monthly modal prices and project next month's market price.",
     "pages/2_Mandi_Price_Intelligence.py"),
    ("03", "Crop Intelligence", "Analyze historical crop output, harvested area, and state-level yield trends.",
     "pages/6_Crop_Intelligence.py"),
    ("04", "Store Demand Intelligence", "Forecast average retail units sold under pricing, promotional, and weather signals.",
     "pages/3_Store_Demand_Intelligence.py"),
    ("05", "Inventory Intelligence", "Assess SKU-level backorder probability from stock, transit, and lead-time signals.",
     "pages/4_Inventory_Intelligence.py"),
    ("06", "Integrated Intelligence", "Combine harvest output with mandi value, and store demand with inventory stock gaps.",
     "pages/5_Integrated_Intelligence.py"),
    ("07", "Reports", "View and export agricultural production, mandi pricing, and inventory data summaries.",
     "pages/8_Reports.py"),
    ("08", "Settings", "Manage optional database connectivity and in-session forecast history.",
     "pages/9_Settings.py"),
]
for i in range(0, len(sections), 2):
    a, b = st.columns(2, gap="medium")
    for c, (num, title, desc, path) in zip((a, b), sections[i:i + 2]):
        with c:
            with st.container(border=True):
                st.caption("Workspace " + num)
                st.subheader(title)
                st.write(desc)
                st.page_link(path, label="Open workspace", use_container_width=True)

section_header("Decision workflow", "Field to market.")
st.markdown(
    "**Field:** estimate crop production → **Market:** forecast mandi price → "
    "**Retail:** project store demand → **Supply:** evaluate backorder risk → "
    "**Action:** plan stock replenishment."
)

caveat("All workspace projections are planning estimates grounded in historical agricultural, market, and supply records.")
