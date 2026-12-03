"""Settings — optional MySQL connection, session preferences, and workspace info."""
import sys
from pathlib import Path

import streamlit as st

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from app.components.ui import page_header, section_header, caveat, kicker  # noqa: E402

page_header(
    "Settings",
    "Configure optional database persistence and manage your current workspace session.",
    breadcrumb=["AgriLink", "Settings"],
)

# ---------------------------------------------------------------------------
# Database (optional) — reuses existing behaviour; schema untouched
# ---------------------------------------------------------------------------
section_header("Database · MySQL (optional)", "Persist forecast history when configured. All forecasts work without it.")

st.markdown(
    "Forecasts are saved to MySQL only when database credentials are configured in the environment. "
    "Without a database, AgriLink keeps your latest estimates in the current session."
)

try:
    from src.database.mysql import is_configured, missing_settings
    if is_configured():
        st.caption("MySQL settings are configured. Use the button below to verify connectivity.")
    else:
        missing = ", ".join(missing_settings())
        st.caption(f"MySQL is optional and currently off. Missing or placeholder variables: {missing}.")
except Exception:  # noqa: BLE001
    st.caption("MySQL configuration status could not be read.")

if st.button("Test MySQL connection", key="settings_mysql_test", type="primary"):
    try:
        from src.database.mysql import test_connection
        with st.spinner("Testing connection"):
            if test_connection():
                st.success("MySQL connected successfully.")
    except Exception as exc:  # noqa: BLE001
        text = str(exc).casefold()
        if "1045" in text or "access denied" in text:
            st.error("MySQL rejected the credentials (access denied). Check the MYSQL_* variables in "
                     "your environment configuration and user privileges.")
        elif "is not configured" in text:
            st.error(exc)
        else:
            st.error("Could not reach MySQL. Verify that the server is running on MYSQL_HOST:MYSQL_PORT "
                     "and that the target database exists.")

# ---------------------------------------------------------------------------
# Session
# ---------------------------------------------------------------------------
section_header("Session", "Manage saved estimates in this browser session.")

saved = [k for k in st.session_state.keys() if isinstance(k, str) and k.startswith("last_")]
st.caption(f"{len(saved)} saved estimate(s) in this session." if saved else "No saved estimates in this session.")

if st.button("Clear saved estimates", key="settings_clear_session"):
    for k in saved:
        del st.session_state[k]
    st.success("Cleared in-session saved estimates.")

# ---------------------------------------------------------------------------
# About
# ---------------------------------------------------------------------------
section_header("About AgriLink", "Field-to-market agricultural decision intelligence.")
kicker("Platform")
st.markdown(
    "**AgriLink** brings together regional crop production forecasting, mandi price analysis, "
    "retail demand estimation, and inventory backorder risk assessment in a unified workspace."
)

caveat("Forecasts and indicators are historical-data estimates intended to support human planning.")
