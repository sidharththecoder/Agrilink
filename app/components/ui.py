"""Shared design system for AgriLink.

Top-header product shell with an edge-to-edge layout, clean horizontal
navigation without overlapping elements, and an agriculture-themed hero header.

The public helpers used by every page are kept stable:
``theme``, ``page_header``, ``module_nav``, ``render_sidebar``, ``load_csv``,
``load_model``, ``log_prediction``, ``show_last_saved``, ``year_note``,
``PRIMARY_GREEN``, ``CREAM``, ``MODULE_LINKS``, ``TRAIN_YEAR_MIN``,
``TRAIN_YEAR_MAX``.
"""
from __future__ import annotations

import html
import streamlit as st

# --------------------------------------------------------------------------
# Brand tokens (kept names for backward compatibility)
# --------------------------------------------------------------------------
PRIMARY_GREEN = "#0E3B2E"
CREAM = "#D6F7E8"
ACCENT = "#5EBE97"

# --------------------------------------------------------------------------
# Navigation
# --------------------------------------------------------------------------
# Real routes only. Paths are relative to app/Home.py.
MODULE_LINKS = [
    ("Dashboard", "Home.py", ":material/dashboard:"),
    ("Farmer Intelligence", "pages/1_Farmer_Intelligence.py", ":material/eco:"),
    ("Mandi Price Intelligence", "pages/2_Mandi_Price_Intelligence.py", ":material/storefront:"),
    ("Crop Intelligence", "pages/6_Crop_Intelligence.py", ":material/agriculture:"),
    ("Store Demand", "pages/3_Store_Demand_Intelligence.py", ":material/shopping_cart:"),
    ("Inventory", "pages/4_Inventory_Intelligence.py", ":material/inventory_2:"),
    ("Integrated Intelligence", "pages/5_Integrated_Intelligence.py", ":material/link:"),
    ("Workspaces", "pages/7_AgriLink_Overall_Dashboard.py", ":material/apps:"),
    ("Reports", "pages/8_Reports.py", ":material/description:"),
    ("Settings", "pages/9_Settings.py", ":material/settings:"),
]

NAV_SECTIONS = [
    ("", [
        ("Dashboard", "Home.py", ":material/dashboard:"),
    ]),
    ("Intelligence", [
        ("Farmer Intelligence", "pages/1_Farmer_Intelligence.py", ":material/eco:"),
        ("Mandi Price Intelligence", "pages/2_Mandi_Price_Intelligence.py", ":material/storefront:"),
        ("Crop Intelligence", "pages/6_Crop_Intelligence.py", ":material/agriculture:"),
    ]),
    ("Retail & Supply", [
        ("Store Demand", "pages/3_Store_Demand_Intelligence.py", ":material/shopping_cart:"),
        ("Inventory", "pages/4_Inventory_Intelligence.py", ":material/inventory_2:"),
    ]),
    ("Integration", [
        ("Integrated Intelligence", "pages/5_Integrated_Intelligence.py", ":material/link:"),
    ]),
    ("", [
        ("Workspaces", "pages/7_AgriLink_Overall_Dashboard.py", ":material/apps:"),
        ("Reports", "pages/8_Reports.py", ":material/description:"),
        ("Settings", "pages/9_Settings.py", ":material/settings:"),
    ]),
]

NAV_SHORT_LABELS = {
    "Home.py": "Dashboard",
    "pages/1_Farmer_Intelligence.py": "Farmer",
    "pages/2_Mandi_Price_Intelligence.py": "Mandi",
    "pages/6_Crop_Intelligence.py": "Crop",
    "pages/3_Store_Demand_Intelligence.py": "Demand",
    "pages/4_Inventory_Intelligence.py": "Inventory",
    "pages/5_Integrated_Intelligence.py": "Integrated",
    "pages/7_AgriLink_Overall_Dashboard.py": "Workspaces",
    "pages/8_Reports.py": "Reports",
    "pages/9_Settings.py": "Settings",
}

# Primary center links vs right-hand utility pills (keeps top bar uncluttered)
PRIMARY_NAV_ITEMS = [
    {"title": "Dashboard", "short": "Dashboard", "path": "Home.py"},
    {"title": "Farmer Intelligence", "short": "Farmer", "path": "pages/1_Farmer_Intelligence.py"},
    {"title": "Mandi Price Intelligence", "short": "Mandi", "path": "pages/2_Mandi_Price_Intelligence.py"},
    {"title": "Crop Intelligence", "short": "Crop", "path": "pages/6_Crop_Intelligence.py"},
    {"title": "Store Demand Intelligence", "short": "Demand", "path": "pages/3_Store_Demand_Intelligence.py"},
    {"title": "Inventory Intelligence", "short": "Inventory", "path": "pages/4_Inventory_Intelligence.py"},
    {"title": "Integrated Intelligence", "short": "Integrated", "path": "pages/5_Integrated_Intelligence.py"},
]

ACTION_NAV_ITEMS = [
    {"title": "Workspaces", "short": "Workspaces", "path": "pages/7_AgriLink_Overall_Dashboard.py"},
    {"title": "Reports", "short": "Reports", "path": "pages/8_Reports.py"},
    {"title": "Settings", "short": "Settings", "path": "pages/9_Settings.py"},
]

TOP_NAV_ITEMS = PRIMARY_NAV_ITEMS + ACTION_NAV_ITEMS

# Bespoke agriculture emblem: sprouting leaf & cultivated field rows
BRAND_MARK_SVG = (
    "<svg width='24' height='24' viewBox='0 0 32 32' fill='none' "
    "xmlns='http://www.w3.org/2000/svg' aria-hidden='true'>"
    "<rect x='1.5' y='1.5' width='29' height='29' rx='8' fill='#0E3B2E' stroke='#5EBE97' stroke-opacity='0.45' stroke-width='1.2'/>"
    "<path d='M16 23V13' stroke='#D6F7E8' stroke-width='1.8' stroke-linecap='round'/>"
    "<path d='M16 14.5C16 10.2 19.6 7.5 24 7.5C24 11.8 20.8 14.8 16 14.5Z' fill='#5EBE97'/>"
    "<path d='M16 16.5C16 12.6 12.6 10.2 8.5 10.2C8.5 14.2 11.6 16.8 16 16.5Z' fill='#D6F7E8' fill-opacity='0.9'/>"
    "<path d='M8 22.5C10.5 20.8 13.3 20.2 16 20.2C18.7 20.2 21.5 20.8 24 22.5' stroke='#5EBE97' stroke-width='1.6' stroke-linecap='round'/>"
    "<path d='M10.5 25.2C12.3 24.1 14.1 23.7 16 23.7C17.9 23.7 19.7 24.1 21.5 25.2' stroke='#2E7D5B' stroke-width='1.5' stroke-linecap='round'/>"
    "</svg>"
)

# Larger centered agriculture emblem for the main Dashboard hero
HERO_LOGO_SVG = (
    "<svg width='44' height='44' viewBox='0 0 48 48' fill='none' "
    "xmlns='http://www.w3.org/2000/svg' aria-hidden='true'>"
    "<rect x='2' y='2' width='44' height='44' rx='14' fill='#0E3B2E' stroke='#5EBE97' stroke-opacity='0.5' stroke-width='1.5'/>"
    "<circle cx='24' cy='24' r='16' fill='#174D38' fill-opacity='0.55'/>"
    "<path d='M24 34V18.5' stroke='#D6F7E8' stroke-width='2.2' stroke-linecap='round'/>"
    "<path d='M24 21C24 14.5 29.2 10.5 35.8 10.5C35.8 17 31 21.5 24 21Z' fill='#5EBE97'/>"
    "<path d='M24 24.2C24 18.4 19 14.8 12.8 14.8C12.8 20.6 17.5 24.5 24 24.2Z' fill='#D6F7E8'/>"
    "<path d='M11.5 33.5C15.4 31 19.6 30 24 30C28.4 30 32.6 31 36.5 33.5' stroke='#5EBE97' stroke-width='2' stroke-linecap='round'/>"
    "<path d='M15 37.5C17.9 36 20.9 35.4 24 35.4C27.1 35.4 30.1 36 33 37.5' stroke='#2E7D5B' stroke-width='1.8' stroke-linecap='round'/>"
    "</svg>"
)


# --------------------------------------------------------------------------
# Theme
# --------------------------------------------------------------------------
def theme():
    """Inject the AgriLink design system. Idempotent; safe to call every rerun."""
    st.markdown(_CSS, unsafe_allow_html=True)


_CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=JetBrains+Mono:wght@400;500&display=swap');

:root{
  --al-bg:#071D16;
  --al-surface:#0E3B2E;
  --al-surface-2:#174D38;
  --al-mid:#2E7D5B;
  --al-accent:#5EBE97;
  --al-text:#D6F7E8;
  --al-text-secondary:rgba(214,247,232,.78);
  --al-text-muted:rgba(214,247,232,.56);
  --al-border:rgba(94,190,151,.22);
  --al-border-strong:rgba(94,190,151,.40);
  --al-accent-soft:rgba(94,190,151,.16);
  --al-accent-hover:#D6F7E8;
  --al-accent-press:#5EBE97;
  --al-accent-ink:#071D16;
  --al-positive:#5EBE97;
  --al-positive-soft:rgba(94,190,151,.16);
  --al-negative:#2E7D5B;
  --al-negative-soft:rgba(46,125,91,.22);
  --al-warning:#5EBE97;
  --al-warning-soft:rgba(94,190,151,.14);
  --al-radius-sm:10px;
  --al-radius:14px;
  --al-radius-lg:20px;
  --al-shadow-sm:0 2px 10px rgba(7,29,22,.35);
  --al-shadow:0 12px 32px rgba(7,29,22,.50);
  --al-font:'Inter',ui-sans-serif,system-ui,-apple-system,'Segoe UI',Roboto,Helvetica,Arial,sans-serif;
  --al-mono:'JetBrains Mono',ui-monospace,SFMono-Regular,Menlo,Consolas,monospace;
  --al-ease:cubic-bezier(.22,1,.36,1);

  --background-color:var(--al-bg);
  --secondary-background-color:var(--al-surface);
  --text-color:var(--al-text);
  --primary-color:var(--al-accent);
  --font:var(--al-font);
}

*,*::before,*::after{box-sizing:border-box;}
html,body{font-family:var(--al-font);color:var(--al-text);}
.stApp{
  background:
    radial-gradient(ellipse at 14% 0%,rgba(23,77,56,.62),transparent 46%),
    radial-gradient(ellipse at 86% 12%,rgba(46,125,91,.28),transparent 40%),
    linear-gradient(165deg,#071D16 0%,#0E3B2E 58%,#071D16 100%)!important;
  background-attachment:fixed!important;
  color:var(--al-text)!important;
}
code,kbd,samp,pre{font-family:var(--al-mono);}
.stMarkdown code{background:var(--al-surface-2)!important;color:var(--al-accent)!important;border:1px solid var(--al-border);border-radius:4px;padding:1px 5px;font-size:.88em;}
.stMarkdown pre{background:var(--al-surface)!important;color:var(--al-text)!important;border:1px solid var(--al-border)!important;border-radius:var(--al-radius-sm)!important;}
.stMarkdown a{color:var(--al-accent);}

[data-testid="stIconMaterial"],span[translate="no"][data-testid="stIconMaterial"]{font-family:"Material Symbols Rounded","Material Icons"!important;font-weight:normal!important;font-style:normal!important;letter-spacing:normal!important;line-height:1!important;text-transform:none!important;}
[data-testid="stIconMaterial"]{color:currentColor!important;}
[data-testid="stSidebar"] [data-testid="stIconMaterial"],[data-testid="stSidebar"] [data-testid="stIconMaterial"] span{color:var(--al-text-muted)!important;}
[data-testid="stPageLink"] a[aria-current="page"] [data-testid="stIconMaterial"]{color:var(--al-accent)!important;}

/* Hide chrome; native sidebar stays as CSS fallback until top nav renders */
[data-testid="stToolbar"],[data-testid="stMainMenu"],[data-testid="stDecoration"],#MainMenu{display:none!important;}
[data-testid="stSidebarNav"]{display:block!important;padding:8px 8px 4px 8px!important;}
[data-testid="stSidebarNavItems"]{gap:2px!important;padding:0!important;margin:0!important;}
[data-testid="stSidebarNavLink"]{min-height:34px!important;border-radius:8px!important;border:1px solid transparent!important;padding:6px 10px!important;font-size:14px!important;font-weight:500!important;color:var(--al-text-secondary)!important;text-decoration:none!important;transition:background .12s var(--al-ease),color .12s var(--al-ease)!important;}
[data-testid="stSidebarNavLink"]:hover{background:var(--al-surface-2)!important;color:var(--al-text)!important;}
[data-testid="stSidebarNavLink"][aria-current="page"]{background:var(--al-accent-soft)!important;color:var(--al-accent)!important;font-weight:600!important;}
[data-testid="stSidebarNavLink"]:focus-visible{outline:2px solid var(--al-accent)!important;outline-offset:1px!important;}
[data-testid="stSidebarNavSeparator"]{background:var(--al-border)!important;opacity:1!important;margin:12px 8px!important;}
body:has(.st-key-al_topnav_shell [data-testid="stPageLink"]) [data-testid="stSidebar"],
body:has(.st-key-al_topnav_shell [data-testid="stPageLink"]) section[data-testid="stSidebar"],
body:has(.st-key-al_topnav_shell [data-testid="stPageLink"]) [data-testid="stSidebarCollapsed"],
body:has(.st-key-al_topnav_shell [data-testid="stExpandSidebarButton"], .st-key-al_topnav_shell [data-testid="stPageLink"]) [data-testid="stExpandSidebarButton"],
body:has(.st-key-al_topnav_shell [data-testid="stPageLink"]) [data-testid="stSidebarCollapseButton"],
body:has(.st-key-al_topnav_shell [data-testid="stPageLink"]) [data-testid="stSidebarNav"]{display:none!important;width:0!important;min-width:0!important;}
[data-testid="stHeader"],header[data-testid="stHeader"],[data-testid="stAppHeader"]{background:transparent!important;height:0!important;min-height:0!important;display:none!important;}

/* ---- Full-width canvas ---- */
[data-testid="stAppViewContainer"],[data-testid="stMain"]{margin-left:0!important;padding-left:0!important;width:100%!important;}
[data-testid="stMainBlockContainer"],.block-container{max-width:1360px!important;width:100%!important;margin:0 auto!important;padding-top:16px!important;padding-left:28px!important;padding-right:28px!important;padding-bottom:64px!important;}

/* ---- Antigravity-inspired Top Navigation Bar (flat width="content" children, zero overlap) ---- */
.st-key-al_topnav_shell{
  display:flex!important;
  flex-direction:row!important;
  flex-wrap:wrap!important;
  align-items:center!important;
  justify-content:flex-start!important;
  gap:8px 6px!important;
  background:rgba(7,29,22,.88)!important;
  backdrop-filter:blur(16px)!important;
  -webkit-backdrop-filter:blur(16px)!important;
  border:1px solid var(--al-border)!important;
  border-radius:16px!important;
  padding:8px 16px!important;
  margin-bottom:22px!important;
  box-shadow:var(--al-shadow-sm)!important;
  width:100%!important;
  position:relative!important;
  z-index:60!important;
}
.st-key-al_topnav_shell [data-testid="stElementContainer"],
.st-key-al_topnav_shell [data-testid="stLayoutWrapper"]{
  width:auto!important;
  min-width:max-content!important;
  flex:0 0 auto!important;
  margin:0!important;
}
.st-key-al_topnav_shell [data-testid="stElementContainer"]:has(.al-top-brand){
  margin-right:auto!important;
  padding-right:10px!important;
}
.al-top-brand{
  display:inline-flex;
  align-items:center;
  gap:9px;
  padding:2px 4px;
  white-space:nowrap;
}
.al-brand-name{
  font-size:15px;
  font-weight:700;
  letter-spacing:-.02em;
  color:var(--al-text);
  line-height:1.1;
}

/* Nav links */
.st-key-al_topnav_shell [data-testid="stPageLink"]{margin:0!important;width:auto!important;}
.st-key-al_topnav_shell [data-testid="stPageLink"] a{
  display:inline-flex!important;
  align-items:center!important;
  justify-content:center!important;
  gap:6px!important;
  min-height:32px!important;
  padding:5px 11px!important;
  border-radius:999px!important;
  font-size:13px!important;
  font-weight:500!important;
  color:var(--al-text-secondary)!important;
  background:transparent!important;
  border:1px solid transparent!important;
  text-decoration:none!important;
  white-space:nowrap!important;
  transition:background .15s var(--al-ease),color .15s var(--al-ease),border-color .15s var(--al-ease)!important;
}
.st-key-al_topnav_shell [data-testid="stPageLink"] a:hover{
  background:var(--al-surface)!important;
  color:var(--al-text)!important;
  border-color:var(--al-border)!important;
}
.st-key-al_topnav_shell [data-testid="stPageLink"] a[aria-current="page"]{
  background:var(--al-accent-soft)!important;
  color:var(--al-accent)!important;
  border-color:var(--al-border-strong)!important;
  font-weight:600!important;
}
.st-key-al_topnav_shell [data-testid="stPageLink"] a[href$="AgriLink_Overall_Dashboard"],
.st-key-al_topnav_shell [data-testid="stPageLink"] a[href$="Reports"]{
  background:var(--al-surface)!important;
  border:1px solid var(--al-border)!important;
  padding:5px 13px!important;
}
.st-key-al_topnav_shell [data-testid="stPageLink"] a[href$="Settings"]{
  background:var(--al-accent)!important;
  color:var(--al-accent-ink)!important;
  border-color:var(--al-accent)!important;
  font-weight:600!important;
  padding:5px 14px!important;
}
.st-key-al_topnav_shell [data-testid="stPageLink"] a[href$="Settings"]:hover,
.st-key-al_topnav_shell [data-testid="stPageLink"] a[href$="Settings"][aria-current="page"]{
  background:var(--al-text)!important;
  border-color:var(--al-text)!important;
  color:var(--al-accent-ink)!important;
}

/* ---- Antigravity-style Centered Dashboard Hero ---- */
.al-hero-announcement{
  display:flex;
  justify-content:center;
  margin:4px auto 18px auto;
}
.al-hero-pill{
  display:inline-flex;
  align-items:center;
  gap:8px;
  padding:5px 14px;
  border-radius:999px;
  background:rgba(14,59,46,.72);
  border:1px solid var(--al-border);
  font-size:12px;
  font-weight:500;
  color:var(--al-text-secondary);
}
.al-hero-pill-badge{
  display:inline-flex;
  align-items:center;
  gap:4px;
  padding:2px 8px;
  border-radius:999px;
  background:var(--al-accent);
  color:var(--al-accent-ink);
  font-size:10px;
  font-weight:700;
  letter-spacing:.03em;
  text-transform:uppercase;
}
.al-hero-stage{
  position:relative;
  border-radius:24px;
  padding:46px 28px 34px 28px;
  margin-bottom:28px;
  text-align:center;
  border:1px solid var(--al-border);
  background:
    radial-gradient(rgba(94,190,151,.22) 1.3px,transparent 1.3px),
    radial-gradient(rgba(46,125,91,.22) 1.1px,transparent 1.1px),
    radial-gradient(ellipse at 50% 0%,rgba(23,77,56,.78),rgba(14,59,46,.52) 55%,rgba(7,29,22,.85) 100%);
  background-size:28px 28px,42px 42px,100% 100%;
  background-position:0 0,14px 14px,0 0;
  box-shadow:var(--al-shadow);
  overflow:hidden;
}
.al-hero-brand-lockup{
  display:inline-flex;
  align-items:center;
  justify-content:center;
  gap:12px;
  margin-bottom:14px;
}
.al-hero-brand-text{
  font-size:22px;
  font-weight:600;
  letter-spacing:-.02em;
  color:var(--al-text);
}
.al-hero-display{
  font-size:46px!important;
  line-height:1.12!important;
  font-weight:600!important;
  letter-spacing:-.035em!important;
  color:var(--al-text)!important;
  max-width:740px;
  margin:0 auto 14px auto!important;
}
.al-hero-lead{
  font-size:15px;
  line-height:1.55;
  color:var(--al-text-secondary);
  max-width:600px;
  margin:0 auto 4px auto;
}

/* Centered Hero CTA buttons */
.st-key-al_hero_ctas{
  display:flex!important;
  flex-direction:row!important;
  flex-wrap:wrap!important;
  justify-content:center!important;
  align-items:center!important;
  gap:12px!important;
  margin-top:-12px!important;
  margin-bottom:26px!important;
}
.st-key-al_hero_ctas > div,
.st-key-al_hero_ctas [data-testid="stLayoutWrapper"],
.st-key-al_hero_ctas [data-testid="stElementContainer"]{
  width:auto!important;
  min-width:max-content!important;
  flex:0 0 auto!important;
}
.st-key-al_hero_ctas [data-testid="stPageLink"] a{
  display:inline-flex!important;
  align-items:center!important;
  justify-content:center!important;
  gap:8px!important;
  padding:10px 22px!important;
  min-height:42px!important;
  border-radius:999px!important;
  font-size:14px!important;
  font-weight:600!important;
  text-decoration:none!important;
  white-space:nowrap!important;
  transition:transform .12s var(--al-ease),background .15s var(--al-ease),border-color .15s var(--al-ease)!important;
}
.st-key-al_hero_ctas [data-testid="stPageLink"] a[href$="Farmer_Intelligence"]{
  background:var(--al-accent)!important;
  color:var(--al-accent-ink)!important;
  border:1px solid var(--al-accent)!important;
}
.st-key-al_hero_ctas [data-testid="stPageLink"] a[href$="Farmer_Intelligence"]:hover{
  background:var(--al-text)!important;
  border-color:var(--al-text)!important;
  transform:translateY(-1px);
}
.st-key-al_hero_ctas [data-testid="stPageLink"] a[href$="Integrated_Intelligence"]{
  background:var(--al-surface-2)!important;
  color:var(--al-text)!important;
  border:1px solid var(--al-border-strong)!important;
}
.st-key-al_hero_ctas [data-testid="stPageLink"] a[href$="Integrated_Intelligence"]:hover{
  background:var(--al-mid)!important;
  border-color:var(--al-accent)!important;
  transform:translateY(-1px);
}

/* ---- Subpage header ---- */
.al-sub-head{
  padding:6px 2px 18px 2px;
  margin-bottom:22px;
  border-bottom:1px solid var(--al-border);
}
.al-crumbs{font-size:12px;color:var(--al-text-muted);display:flex;align-items:center;gap:8px;flex-wrap:wrap;margin-bottom:8px;font-weight:500;}
.al-crumbs .al-crumb-sep{color:var(--al-border-strong);}
.al-crumbs .al-crumb-current{color:var(--al-accent);}
.al-sub-head h1{font-size:32px!important;line-height:1.15!important;font-weight:600!important;letter-spacing:-.025em!important;color:var(--al-text)!important;margin:0 0 6px 0!important;padding:0!important;}
.al-hero-sub{font-size:14px!important;color:var(--al-text-secondary)!important;margin:0!important;line-height:1.5!important;max-width:760px;}

/* fallback module rail */
[data-testid="stVerticalBlockBorderWrapper"]:has(.al-modulerail-head){padding:12px 16px!important;background:var(--al-surface)!important;border-color:var(--al-border)!important;}
.al-modulerail-head{font-size:11px;font-weight:500;color:var(--al-text-muted);margin:0 0 8px 0;}
[data-testid="stVerticalBlockBorderWrapper"]:has(.al-modulerail-head) [data-testid="stPageLink"] a{min-height:28px!important;padding:4px 8px!important;font-size:12px!important;}

/* ---- headings ---- */
h1,h2,h3,h4{font-family:var(--al-font)!important;color:var(--al-text)!important;letter-spacing:-.015em;font-weight:600!important;}
h2{font-size:19px!important;margin:0 0 4px 0!important;}
h3{font-size:15px!important;margin:0 0 4px 0!important;}
p,label,span,div{font-family:var(--al-font);}
.stMarkdown p,[data-testid="stCaptionContainer"],.stCaption{color:var(--al-text-secondary);}
small,.stCaption p,[data-testid="stCaptionContainer"] p{color:var(--al-text-muted);font-size:12px;line-height:1.5;}

/* ---- section header ---- */
.al-section{margin:26px 0 14px 0;}
.al-section-head{display:flex;align-items:baseline;justify-content:space-between;gap:16px;flex-wrap:wrap;margin-bottom:10px;}
.al-section-title{font-size:16px;font-weight:600;color:var(--al-text);letter-spacing:-.01em;}
.al-section-sub{font-size:13px;color:var(--al-text-muted);margin-top:2px;}
.al-kicker{font-size:11px;font-weight:600;color:var(--al-accent);letter-spacing:.02em;text-transform:uppercase;margin-bottom:4px;}

/* ---- cards ---- */
.al-card{background:var(--al-surface);border:1px solid var(--al-border);border-radius:var(--al-radius);padding:20px;box-shadow:var(--al-shadow-sm);}
.al-card-pad-sm{padding:14px 16px;}

[data-testid="stVerticalBlockBorderWrapper"],[data-testid="stExpander"],[data-testid="stForm"]{background:var(--al-surface)!important;border:1px solid var(--al-border)!important;border-radius:var(--al-radius)!important;box-shadow:var(--al-shadow-sm)!important;}
[data-testid="stForm"]{padding:16px 18px!important;}
[data-testid="stExpander"] summary{font-weight:500;color:var(--al-text);}

/* ---- metrics ---- */
[data-testid="stMetric"]{background:var(--al-surface);border:1px solid var(--al-border);border-radius:var(--al-radius);padding:16px 18px!important;box-shadow:var(--al-shadow-sm);}
[data-testid="stMetricLabel"],[data-testid="stMetricLabel"] p{color:var(--al-text-muted)!important;font-size:12px!important;font-weight:500!important;}
[data-testid="stMetricValue"]{color:var(--al-text)!important;font-weight:600!important;font-family:var(--al-mono)!important;font-variant-numeric:tabular-nums!important;font-size:24px!important;letter-spacing:-.01em!important;}
[data-testid="stMetricDelta"]{font-weight:500!important;font-variant-numeric:tabular-nums!important;font-size:12px!important;}
[data-testid="stMetricDelta"] svg{display:none!important;}

.al-metric{background:var(--al-surface);border:1px solid var(--al-border);border-radius:var(--al-radius);padding:16px 18px;box-shadow:var(--al-shadow-sm);height:100%;display:flex;flex-direction:column;gap:4px;}
.al-metric-label{font-size:12px;font-weight:500;color:var(--al-text-muted);}
.al-metric-value{font-size:24px;font-weight:600;color:var(--al-text);font-family:var(--al-mono);font-variant-numeric:tabular-nums;letter-spacing:-.01em;line-height:1.15;}
.al-metric-sub{font-size:12px;color:var(--al-text-secondary);}
.al-metric-value.al-pos{color:var(--al-accent);}
.al-metric-value.al-neg{color:var(--al-text);}

.al-num,.stMetric [data-testid="stMetricValue"]{font-variant-numeric:tabular-nums;}

/* ---- status / badges ---- */
.al-badge{display:inline-flex;align-items:center;gap:6px;font-size:11px;font-weight:500;color:var(--al-text-secondary);background:var(--al-surface-2);border:1px solid var(--al-border);border-radius:999px;padding:2px 10px;line-height:1.6;}
.al-dot{width:7px;height:7px;border-radius:50%;background:var(--al-mid);flex:0 0 7px;}
.al-dot-pos{background:var(--al-accent);}
.al-dot-neg{background:var(--al-text);}
.al-dot-warn{background:var(--al-accent);}
.al-status-pos{color:var(--al-accent);background:var(--al-accent-soft);border-color:var(--al-border);}
.al-status-neg{color:var(--al-text);background:var(--al-surface-2);border-color:var(--al-border-strong);}
.al-status-warn{color:var(--al-accent);background:var(--al-accent-soft);border-color:var(--al-border);}

/* ---- prediction result panel ---- */
.result-panel{padding:22px 24px;border-radius:var(--al-radius);border:1px solid var(--al-border-strong);background:var(--al-surface);box-shadow:var(--al-shadow-sm);}
.result-panel .al-kicker{color:var(--al-accent);}
.result-value{font-size:32px;font-weight:600;font-family:var(--al-mono);font-variant-numeric:tabular-nums;color:var(--al-text);letter-spacing:-.01em;line-height:1.1;margin:6px 0 8px 0;}
.result-sub{font-size:13px;color:var(--al-text-secondary);line-height:1.5;}

/* ---- alerts ---- */
[data-testid="stAlert"]{border-radius:var(--al-radius)!important;border:1px solid var(--al-border)!important;}
[data-testid="stAlert"] p{font-size:13px!important;color:var(--al-text);}
div[data-testid="stAlert"]{background:var(--al-surface-2)!important;}
[data-testid="stAlertContainer"]{background:transparent!important;}

/* ---- buttons ---- */
.stButton>button,.stFormSubmitButton>button,.stDownloadButton>button,[data-testid="stPageLink"] a.al-btn{appearance:none;font-family:var(--al-font)!important;font-weight:600!important;font-size:14px!important;border-radius:999px!important;padding:.5rem 1.2rem!important;min-height:38px!important;transition:background .12s var(--al-ease),color .12s var(--al-ease),border-color .12s var(--al-ease),transform .08s var(--al-ease)!important;cursor:pointer;}
.stButton>button[kind="primary"],.stFormSubmitButton>button[kind="primary"],.stButton>button[data-testid="baseButton-primary"]{background:var(--al-accent)!important;color:var(--al-accent-ink)!important;border:1px solid var(--al-accent)!important;}
.stButton>button[kind="primary"]:hover,.stFormSubmitButton>button[kind="primary"]:hover{background:var(--al-text)!important;border-color:var(--al-text)!important;}
.stButton>button[kind="primary"]:active,.stFormSubmitButton>button[kind="primary"]:active{background:var(--al-accent)!important;transform:scale(.98);}
.stButton>button[kind="secondary"],.stFormSubmitButton>button[kind="secondary"],.stButton>button[kind="tertiary"],.stDownloadButton>button{background:var(--al-surface-2)!important;color:var(--al-text)!important;border:1px solid var(--al-border-strong)!important;}
.stButton>button[kind="secondary"]:hover,.stFormSubmitButton>button[kind="secondary"]:hover,.stDownloadButton>button:hover{background:var(--al-mid)!important;border-color:var(--al-accent)!important;color:var(--al-text)!important;}
.stButton>button:focus-visible,.stFormSubmitButton>button:focus-visible,.stDownloadButton>button:focus-visible{outline:2px solid var(--al-accent)!important;outline-offset:2px!important;}
.stButton>button:disabled,.stFormSubmitButton>button:disabled{opacity:.5;cursor:not-allowed;}

/* ---- inputs ---- */
.stTextInput input,.stNumberInput input,.stDateInput input,.stTextArea textarea,[data-baseweb="input"] input,[data-baseweb="textarea"] textarea{background:var(--al-surface-2)!important;color:var(--al-text)!important;border-radius:var(--al-radius-sm)!important;border:1px solid var(--al-border-strong)!important;font-size:14px!important;}
.stTextInput input::placeholder,.stTextArea textarea::placeholder{color:var(--al-text-muted)!important;opacity:1!important;}
.stTextInput input:focus,.stNumberInput input:focus,.stDateInput input:focus,.stTextArea textarea:focus{border-color:var(--al-accent)!important;box-shadow:0 0 0 3px var(--al-accent-soft)!important;}
[data-baseweb="select"]>div{background:var(--al-surface-2)!important;border-radius:var(--al-radius-sm)!important;border:1px solid var(--al-border-strong)!important;color:var(--al-text)!important;}
[data-baseweb="select"] *{color:var(--al-text)!important;}
[data-baseweb="popover"],[data-baseweb="popover"]>div,[data-baseweb="menu"]{background:var(--al-surface)!important;border:1px solid var(--al-border-strong)!important;border-radius:var(--al-radius)!important;box-shadow:var(--al-shadow)!important;}
[data-baseweb="popover"] [role="option"]{background:var(--al-surface)!important;color:var(--al-text)!important;font-size:13px;}
[data-baseweb="popover"] [role="option"]:hover,[data-baseweb="popover"] [role="option"][aria-selected="true"]{background:var(--al-surface-2)!important;color:var(--al-accent)!important;}
label,[data-testid="stWidgetLabel"]{font-size:13px!important;font-weight:500!important;color:var(--al-text-secondary)!important;}
[data-testid="stWidgetLabel"] p{font-size:13px!important;font-weight:500!important;}

button[data-testid="stNumberInputStepUp"],button[data-testid="stNumberInputStepDown"],.stNumberInput button{border-color:var(--al-border)!important;color:var(--al-text-secondary)!important;background:var(--al-surface-2)!important;}

/* ---- tabs ---- */
[data-testid="stTabs"] button[role="tab"]{font-weight:500;color:var(--al-text-muted);}
[data-testid="stTabs"] button[role="tab"][aria-selected="true"]{color:var(--al-accent);}
[data-testid="stTabs"] [data-baseweb="tab-highlight"]{background-color:var(--al-accent)!important;}

/* ---- dataframe ---- */
[data-testid="stDataFrame"]{border:1px solid var(--al-border);border-radius:var(--al-radius);overflow:hidden;}
[data-testid="stDataFrame"] *{font-family:var(--al-font);}
[data-testid="stTable"]{border:1px solid var(--al-border);border-radius:var(--al-radius);overflow:hidden;}

/* ---- divider ---- */
hr,[data-testid="stDivider"]{border-color:var(--al-border)!important;margin:20px 0!important;}

/* ---- progress ---- */
[data-testid="stProgress"]>div>div{background:var(--al-accent)!important;}
[data-testid="stProgress"]>div{background:var(--al-surface-2)!important;border-radius:6px!important;}

/* ---- empty / error states ---- */
.al-empty{background:var(--al-surface);border:1px dashed var(--al-border-strong);border-radius:var(--al-radius);padding:28px 24px;text-align:center;}
.al-empty-title{font-size:14px;font-weight:600;color:var(--al-text);margin-bottom:4px;}
.al-empty-msg{font-size:13px;color:var(--al-text-muted);max-width:440px;margin:0 auto;line-height:1.5;}

/* ---- caveat note ---- */
.al-caveat{font-size:12px;color:var(--al-text-muted);line-height:1.5;border-left:2px solid var(--al-border-strong);padding-left:10px;margin:8px 0;}

/* ---- insight row ---- */
.al-insight{display:flex;align-items:flex-start;gap:10px;padding:10px 0;border-bottom:1px solid var(--al-border);font-size:13px;color:var(--al-text-secondary);line-height:1.5;}
.al-insight:last-child{border-bottom:0;}
.al-insight .al-dot{margin-top:6px;}

@media (max-width:960px){
  .st-key-al_top_actions{margin-left:0!important;}
  .al-hero-display{font-size:34px!important;}
}
@media (max-width:760px){
  [data-testid="stMainBlockContainer"],.block-container{padding-left:14px!important;padding-right:14px!important;}
  .st-key-al_topnav_shell{padding:10px 12px!important;border-radius:14px!important;}
  .al-hero-stage{padding:32px 18px 26px 18px;}
  .al-hero-display{font-size:28px!important;}
  .al-sub-head h1{font-size:24px!important;}
  [data-testid="stMetricValue"],.al-metric-value{font-size:20px!important;}
}
@media (prefers-reduced-motion:reduce){*{transition:none!important;animation:none!important;}}
</style>
"""


# --------------------------------------------------------------------------
# Top navigation & header
# --------------------------------------------------------------------------
def render_sidebar():
    """Compatibility no-op: navigation lives in the full-width top header bar."""
    return None


def _render_top_nav(key_prefix="al_topnav"):
    """Render a clean, overlap-free Antigravity-style horizontal top bar."""
    with st.container(
        key=f"{key_prefix}_shell",
        horizontal=True,
        horizontal_alignment="left",
        vertical_alignment="center",
        gap="small",
    ):
        st.markdown(
            "<div class='al-top-brand'>"
            f"{BRAND_MARK_SVG}"
            "<span class='al-brand-name'>AgriLink</span>"
            "</div>",
            unsafe_allow_html=True,
            width="content",
        )
        for item in TOP_NAV_ITEMS:
            st.page_link(item["path"], label=item["short"], width="content")


def module_nav():
    """Compact in-page navigation rail with a link to every workspace."""
    with st.container(border=True):
        st.markdown("<div class='al-modulerail-head'>Workspaces</div>", unsafe_allow_html=True)
        cols = st.columns(5, gap="small")
        for index, (label, path, _icon) in enumerate(MODULE_LINKS):
            with cols[index % len(cols)]:
                st.page_link(path, label=NAV_SHORT_LABELS.get(path, label), use_container_width=True)


# --------------------------------------------------------------------------
# Page header & Dashboard hero
# --------------------------------------------------------------------------
def page_header(title, subtitle, breadcrumb=None, show_heading=True):
    """Apply wide collapsed-sidebar config, theme, top navigation bar, and optional page header."""
    try:
        st.set_page_config(
            page_title=f"AgriLink · {title}",
            page_icon=":material/eco:",
            layout="wide",
            initial_sidebar_state="collapsed",
            menu_items={},
        )
    except st.errors.StreamlitAPIException:
        pass

    theme()
    _render_top_nav()

    if not show_heading:
        return

    crumbs = ["AgriLink", title] if breadcrumb is None else list(breadcrumb)
    sep = "<span class='al-crumb-sep'>/</span>"
    crumb_html = sep.join(
        f"<span class='al-crumb-current'>{html.escape(c)}</span>"
        if i == len(crumbs) - 1
        else f"<span>{html.escape(c)}</span>"
        for i, c in enumerate(crumbs)
    )

    st.markdown(
        "<div class='al-sub-head'>"
        f"<div class='al-crumbs'>{crumb_html}</div>"
        f"<h1>{html.escape(title)}</h1>"
        f"<p class='al-hero-sub'>{html.escape(subtitle)}</p>"
        "</div>",
        unsafe_allow_html=True,
    )


def dashboard_hero(headline, subtitle, pill_text="Crop · Mandi · Demand · Inventory"):
    """Render the Antigravity-style centered hero section with an agriculture emblem and CTAs."""
    st.markdown(
        "<div class='al-hero-announcement'>"
        "<div class='al-hero-pill'>"
        "<span class='al-hero-pill-badge'>Dashboard</span>"
        f"<span>{html.escape(pill_text)}</span>"
        "</div>"
        "</div>"
        "<div class='al-hero-stage'>"
        "<div class='al-hero-brand-lockup'>"
        f"{HERO_LOGO_SVG}"
        "<span class='al-hero-brand-text'>AgriLink</span>"
        "</div>"
        f"<h1 class='al-hero-display'>{html.escape(headline)}</h1>"
        f"<p class='al-hero-lead'>{html.escape(subtitle)}</p>"
        "</div>",
        unsafe_allow_html=True,
    )

    with st.container(key="al_hero_ctas", horizontal=True, horizontal_alignment="center", gap="small"):
        st.page_link("pages/1_Farmer_Intelligence.py", label="Farmer Forecast", width="content")
        st.page_link("pages/5_Integrated_Intelligence.py", label="Integrated Intelligence", width="content")


# --------------------------------------------------------------------------
# Small components
# --------------------------------------------------------------------------
def kicker(text):
    st.markdown(f"<div class='al-kicker'>{text}</div>", unsafe_allow_html=True)


def section_header(title, subtitle=None, kicker_text=None, right=None):
    """Consistent section header with optional subtitle and right-side note."""
    sub = f"<div class='al-section-sub'>{subtitle}</div>" if subtitle else ""
    kick = f"<div class='al-kicker'>{kicker_text}</div>" if kicker_text else ""
    right_html = f"<div class='al-section-sub'>{right}</div>" if right else ""
    st.markdown(
        "<div class='al-section'><div class='al-section-head'>"
        f"<div>{kick}<div class='al-section-title'>{title}</div>{sub}</div>"
        f"{right_html}</div></div>",
        unsafe_allow_html=True,
    )


def metric_card(label, value, sub=None, tone="default", kicker_text=None):
    """Quiet stat card: label + tabular figure + optional comparison."""
    kick = f"<div class='al-kicker'>{kicker_text}</div>" if kicker_text else ""
    val_cls = ""
    if tone == "positive":
        val_cls = "al-pos"
    elif tone == "negative":
        val_cls = "al-neg"
    sub_html = f"<div class='al-metric-sub'>{sub}</div>" if sub else ""
    st.markdown(
        f"<div class='al-metric'>{kick}"
        f"<div class='al-metric-label'>{label}</div>"
        f"<div class='al-metric-value {val_cls}'>{value}</div>"
        f"{sub_html}</div>",
        unsafe_allow_html=True,
    )


def status_badge(text, tone="neutral"):
    cls = {"neutral": "", "positive": "al-status-pos", "negative": "al-status-neg", "warning": "al-status-warn"}.get(tone, "")
    dot = {"neutral": "", "positive": "al-dot-pos", "negative": "al-dot-neg", "warning": "al-dot-warn"}.get(tone, "")
    st.markdown(
        f"<span class='al-badge {cls}'><span class='al-dot {dot}'></span>{text}</span>",
        unsafe_allow_html=True,
    )


def empty_state(title, message, icon=":material/inbox:"):
    st.markdown(
        f"<div class='al-empty'>"
        f"<div class='al-empty-title'>{title}</div>"
        f"<div class='al-empty-msg'>{message}</div>"
        f"</div>",
        unsafe_allow_html=True,
    )


def caveat(text):
    st.markdown(f"<div class='al-caveat'>{text}</div>", unsafe_allow_html=True)


def prediction_result(kicker_text, value, subtitle=None, meta=None):
    """One clear prediction moment."""
    meta_html = f"<div class='al-caveat' style='border:0;padding-left:0;margin-top:8px;'>{meta}</div>" if meta else ""
    sub = f"<div class='result-sub'>{subtitle}</div>" if subtitle else ""
    st.markdown(
        f"<div class='result-panel'><div class='al-kicker'>{kicker_text}</div>"
        f"<div class='result-value'>{value}</div>{sub}{meta_html}</div>",
        unsafe_allow_html=True,
    )


# --------------------------------------------------------------------------
# Caching helpers
# --------------------------------------------------------------------------
@st.cache_data(show_spinner=False)
def load_csv(path, **kwargs):
    import pandas as pd
    return pd.read_csv(path, **kwargs)


@st.cache_resource(show_spinner="Loading prediction engine")
def load_model(path):
    import joblib
    return joblib.load(path)


# --------------------------------------------------------------------------
# Prediction persistence
# --------------------------------------------------------------------------
def log_prediction(module, inputs, outputs):
    """Remember a prediction for this session and, if configured, save it to MySQL."""
    import time
    st.session_state[f"last_{module}"] = {
        "module_name": module, "inputs": inputs, "outputs": outputs,
        "created_at": time.strftime("%Y-%m-%d %H:%M:%S"),
    }
    try:
        from src.database.mysql import is_configured, save_prediction
        if is_configured():
            save_prediction(module, inputs, outputs)
    except Exception:
        pass


def recent_predictions(limit=8):
    """Recent predictions: latest saved MySQL rows if available, plus session memory."""
    rows = []
    try:
        from src.database.mysql import get_latest_predictions
        for module in ("farmer", "mandi", "demand", "inventory",
                       "integrated_farmer_mandi", "store_inventory_integrated"):
            try:
                for r in get_latest_predictions(module, 3):
                    rows.append(r)
            except Exception:
                continue
    except Exception:
        pass

    for key, rec in st.session_state.items():
        if isinstance(key, str) and key.startswith("last_") and isinstance(rec, dict) and "outputs" in rec:
            rows.append(rec)

    def _ts(r):
        return str(r.get("created_at", ""))

    rows.sort(key=_ts, reverse=True)
    return rows[:limit]


def show_last_saved(module, title):
    """Show the most recent saved result for a module."""
    record = None
    try:
        from src.database.mysql import get_latest_predictions
        rows = get_latest_predictions(module, 1)
        record = rows[0] if rows else None
    except Exception:
        record = None
    if record is None:
        record = st.session_state.get(f"last_{module}")
    if not record:
        return
    outputs = ", ".join(
        f"{k.replace('_', ' ')}: {v:,.2f}" if isinstance(v, (int, float)) else f"{k}: {v}"
        for k, v in record["outputs"].items()
    )
    st.caption(f"Last saved {title} · {record['created_at']} · {outputs}")


TRAIN_YEAR_MIN, TRAIN_YEAR_MAX = 2001, 2022


def year_note(year):
    """Caption shown when the prediction year is outside the years the data covers."""
    if year < TRAIN_YEAR_MIN or year > TRAIN_YEAR_MAX:
        return (f"Historical records cover {TRAIN_YEAR_MIN}-{TRAIN_YEAR_MAX}. For {year}, the estimate uses the closest "
                "learned baseline pattern.")
    return None
