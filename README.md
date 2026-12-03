# 🌾 AgriLink — Agricultural Decision Intelligence Platform

**AgriLink** is a local, prototype **machine-learning + Streamlit** platform for agricultural decision support. It combines **crop production**, **mandi prices**, **retail store demand**, and **inventory backorder risk**, then applies transparent rule-based integration. Predictions are historical-data estimates for human review—not guarantees, profit advice, or autonomous recommendations.

---

## Problem Statement

Agricultural and agri-retail planning often relies on disconnected sources: field-level crop production records, mandi wholesale price series, retail demand signals, and warehouse inventory indicators. Decision-makers need a unified interface to explore historical trends, generate data-driven forecasts, and evaluate combined signals without assuming unverified links across datasets. **AgriLink** addresses this by pairing four independent machine-learning pipelines with transparent, rule-based cross-module workflows and explicit data caveats.

---

## Objectives

1. **Farmer Intelligence:** Estimate crop production (in tonnes) from state, district, crop, season, agricultural year, and cultivated area. *(Note: a dedicated yield prediction model is planned for future work.)*
2. **Mandi Price Intelligence:** Visualize historical monthly modal prices and forecast next-month modal price (₹/quintal) by state and commodity using historical price lags.
3. **Store Demand Intelligence:** Forecast retail units sold across market, pricing, weather, holiday, and seasonality inputs by averaging predictions across 100 store–product pairs.
4. **Inventory Intelligence:** Classify SKU-level backorder risk (`went_on_backorder`) and output calibrated risk indicators from supply-chain features.
5. **Rule-Based Cross-Module Integration:**
   - **Farmer + Mandi:** Compute indicative gross value (`predicted production in tonnes × 10 quintals/tonne × predicted price in ₹/quintal`) without claiming net profit or causal proof.
   - **Store Demand + Inventory:** Combine independent demand forecasts and backorder probabilities with a simple stock-gap planning estimate (`max(0, demand - (stock + ordered))`) without fabricating a Product ID-to-SKU join.
6. **Optional Persistence:** Log predictions in Streamlit session state by default, with optional MySQL storage (`prediction_logs`) when configured via `.env`.

---

## Intended Users & Scope

- **Target Users:** BTech project evaluators, developers extending the prototype, farmers, agricultural advisors, market analysts, and retail/inventory planners acting as human decision-makers.
- **Prototype Boundaries:** This is a local academic prototype—not a production service. It does not include user authentication, multi-tenancy, a public REST API, or autonomous decision execution.

---

## Key Features

- **Four End-to-End Scikit-Learn Pipelines:** Random Forest models serialized with Joblib (`pipeline`, `features`, `target`) using `ColumnTransformer` preprocessing inside each pipeline to avoid data leakage.
- **Interactive Streamlit Multi-Page App:** Ten routes featuring a full-width top navigation bar, Midnight Emerald theme, and centered Dashboard hero (`app/Home.py` + `app/pages/1`–`9`).
- **Farmer Production Forecasting:** State, district, crop, season, year, and area inputs with `year_start` compatibility handling and a configurable `yield_trend_factor` adjustment.
- **Mandi Price Forecasting:** Monthly modal-price history charts, latest observed price, and next-month estimates powered by `lag_1` and `lag_3_mean` features.
- **Retail & Inventory Risk Support:** Demand estimation across 100 store–product pairs (`predict_demand_any_store_product`) alongside SKU-level backorder probability (`predict_proba`) and risk indicators.
- **Integrated Decision Workspaces:** Side-by-side Farmer–Mandi gross value estimation and Store–Inventory stock-gap planning on `5_Integrated_Intelligence.py`.
- **Analytics & Downloadable Reports:** Historical crop analytics (`6_Crop_Intelligence.py`), platform workspace directory (`7_AgriLink_Overall_Dashboard.py`), and regional/commodity/retail summary tables with CSV export (`8_Reports.py`).
- **Offline Evaluation & Explainability:** Saved holdout metrics, EDA reports, and SHAP feature-importance artifacts stored under `reports/`.
- **Optional Database Logging:** Automatic `.env` credential loading (`python-dotenv`), safe configuration validation, session-state fallback, and SQLite-backed storage unit tests (`tests/test_storage.py`).

---

## Technology Stack

| Layer | Technologies Used |
|---|---|
| **Language** | Python, SQL |
| **Web Interface** | Streamlit (multipage app, custom CSS & Plotly charts via `app/components/`) |
| **Data Processing** | pandas, NumPy |
| **Machine Learning** | scikit-learn (`RandomForestRegressor`, `RandomForestClassifier`, `Pipeline`, `ColumnTransformer`, `SimpleImputer`, `OneHotEncoder`, `StandardScaler`, `DummyRegressor` / `DummyClassifier`) |
| **Model Serialization** | Joblib (`.joblib`), Git LFS |
| **Visualization & Explainability** | Plotly, Matplotlib, Seaborn, SHAP (offline generation) |
| **Database & Config** | MySQL (optional), SQLAlchemy, PyMySQL, `python-dotenv` (`.env`) |
| **Testing** | `unittest` (in-memory SQLite storage and configuration tests in `tests/test_storage.py`) |

> **Runtime Note:** Repository documentation targets Python `3.11+`, while the local development `.venv` runs Python `3.9.6` with `scikit-learn 1.6.1` loading `1.8.0` model artifacts (`InconsistentVersionWarning` is observed during inference). Dependency and runtime version alignment is tracked in Future Work.

---

## System Architecture

```text
Raw Datasets (data/raw/*)
    │
    ▼  src/preprocessing/pipelines.py & notebooks/01–04
Cleaned Datasets (data/cleaned/*)
    │
    ├──► src/models/train_*.py & scripts/train_all.py
    │        └─► Saved Pipelines: models/<module>/<module>.joblib
    │
    └──► src/integration/farmer_mandi.py
             └─► Integrated Dataset: data/cleaned/integration/farmer_mandi_integrated.csv

Saved Pipelines + Cleaned Data
    │
    ▼  src/prediction/predictor.py (Streamlit-free inference & integration math)
    │
    ▼  app/Home.py + app/pages/1–9 (Streamlit UI)
    │
    ▼  app/components/ui.py::log_prediction
Session State (always) ──► Optional MySQL via src/database/* (prediction_logs)
```

### Application Pages

| Route / File | Role |
|---|---|
| `app/Home.py` | **Dashboard** — platform overview, hero navigation, agricultural/market/retail/inventory KPIs, historical trends, and recent predictions |
| `app/pages/1_Farmer_Intelligence.py` | **Farmer Intelligence** — crop production estimation with `year_start` mapping and `yield_trend_factor` |
| `app/pages/2_Mandi_Price_Intelligence.py` | **Mandi Price Intelligence** — historical monthly price trends and next-month modal price forecast |
| `app/pages/3_Store_Demand_Intelligence.py` | **Store Demand Intelligence** — units-sold forecast averaged across 100 store–product pairs |
| `app/pages/4_Inventory_Intelligence.py` | **Inventory Intelligence** — SKU backorder probability and risk classification |
| `app/pages/5_Integrated_Intelligence.py` | **Integrated Intelligence** — Farmer+Mandi indicative gross value and Store+Inventory stock-gap workflows |
| `app/pages/6_Crop_Intelligence.py` | **Crop Intelligence** — crop-level historical production analytics (no separate ML model) |
| `app/pages/7_AgriLink_Overall_Dashboard.py` | **Workspaces** — platform coverage summary, workspace directory, and field-to-market workflow |
| `app/pages/8_Reports.py` | **Reports** — regional crop, mandi commodity, and retail demand summaries with CSV downloads |
| `app/pages/9_Settings.py` | **Settings** — optional MySQL connection diagnostics, session state overview, and platform info |

---

## Machine Learning Models & Holdout Performance

All four models are trained chronologically (80/20 time-based split for Farmer, Mandi, and Demand) or via stratified 80/20 split (Inventory) with preprocessing fitted strictly on training data.

| Module | Artifact | Features | Target | Holdout Metrics |
|---|---|---|---|---|
| **Farmer** | `models/farmer/farmer.joblib` | `year_start`, `state_name`, `district_name`, `crop_name`, `season`, `area` | `production` (tonnes) | R² `0.7906`, MAE `337,620.22`, RMSE `10,438,189.78` *(Dummy baseline MAE: `1,819,276.59`)* |
| **Mandi** | `models/mandi/mandi.joblib` | `State`, `Commodity`, `year`, `month`, `lag_1`, `lag_3_mean` | Next-month `Modal_Price` (₹/quintal) | R² `0.7438`, MAE `931.07`, RMSE `7,188.69` *(Dummy baseline MAE: `3,447.95`)* |
| **Demand** | `models/demand/demand.joblib` | `year`, `month`, `dayofweek`, `Store ID`, `Product ID`, `Category`, `Region`, `Inventory Level`, `Units Ordered`, `Price`, `Discount`, `Competitor Pricing`, `Holiday/Promotion`, `Weather Condition`, `Seasonality` | `Units Sold` | R² `0.3243`, MAE `69.42`, RMSE `88.98` *(Dummy baseline MAE: `88.81`; moderate fit)* |
| **Inventory** | `models/inventory/inventory.joblib` | All supply-chain columns except `went_on_backorder`, `sku`, and `Validation` | `went_on_backorder` | Accuracy `0.9275`, Precision `0.6898`, Recall `0.7107`, F1 `0.7001`, ROC-AUC `0.9513` *(Dummy baseline accuracy: `0.8809`)* |

**Key Modeling Safeguards:**
- `Total` season rows are retained in the cleaned Farmer CSV for analytics but excluded from model training to prevent double-counting.
- `Demand Forecast` is retained in the cleaned Demand CSV but excluded from model input features to prevent target leakage.
- `sku` and `Validation` are excluded from Inventory features, and `class_weight="balanced"` is applied after the train/test split.
- Full evaluation JSONs, confusion matrices, and validation notes are stored in `reports/model_evaluation/`.

---

## Cross-Module Integration Logic

- **Farmer + Mandi (`src/integration/farmer_mandi.py`):**
  - Uses explicit `CROP_ALIASES` and `STATE_ALIASES` (`Commodity_key` / `State_key`) with a July–June agricultural year mapping and observation-weighted annual mandi price averages.
  - Produces `data/cleaned/integration/farmer_mandi_integrated.csv` (**240,581** inner-joined rows, **67.05%** match rate across **32 states** and **62 crops** for **2001–2022**).
  - `indicative_gross_value` = `max(0, production) × 10 × max(0, price)`. Alias matching indicates approximate alignment rather than guaranteed identical commodity grades, and gross value does not represent farmer profit.
- **Store Demand + Inventory (`src/prediction/predictor.py`):**
  - Runs the demand and inventory models independently and calculates `stock_gap(demand, stock, ordered)` returning `(available, gap)` where `available = max(0, stock + ordered)` and `gap = max(0, demand - available)`.
  - There is **no verified Store `Product ID` ↔ Inventory `sku` join** and **no Level-2 four-module meta-model**; integration remains transparent Level-1 rule-based logic.

---

## Datasets & Project Structure

| Dataset | Cleaned Artifact | Size & Notes |
|---|---|---|
| **Farmer** | `data/cleaned/farmer/crop_production_cleaned.csv` | **402,102 rows** (2001–02 to 2022–23); raw source preserved |
| **Mandi** | `data/cleaned/mandi/mandi_prices_monthly_cleaned.csv` | **461,777 rows** (2001–2023, `46,174,471` observation records); raw yearly CSVs are not bundled in the repository |
| **Demand** | `data/cleaned/demand/store_demand_cleaned.csv` | **73,100 rows** (synthetic retail dataset; 5 stores × 20 products = 100 pairs) |
| **Inventory** | `data/cleaned/inventory/inventory_cleaned.csv` | **15,243 rows** (`Validation` removed; `sku` excluded from modeling) |
| **Integration** | `data/cleaned/integration/farmer_mandi_integrated.csv` | **240,581 rows** (inner-joined agricultural years 2001–2022) |

```text
AgriLink 7/
├── app/
│   ├── Home.py                       # Dashboard entry point
│   ├── components/                   # Shared UI theme, navigation, charts, logging
│   └── pages/                        # Pages 1_Farmer ... 9_Settings
├── src/
│   ├── preprocessing/pipelines.py    # Raw-to-cleaned data pipelines
│   ├── models/                       # Training scripts and shared pipeline utilities
│   ├── prediction/predictor.py       # Inference and rule-based integration helpers
│   ├── integration/farmer_mandi.py   # Alias mapping and annual integration builder
│   ├── database/                     # Optional MySQL engine, queries, row helpers
│   ├── visualization/plots.py        # Matplotlib chart helpers
│   └── explainability/run_shap.py    # Offline SHAP summary & importance generator
├── scripts/                          # train_all.py, run_mac.sh, run_windows.bat
├── notebooks/                        # EDA & cleaning notebooks (01–04)
├── data/                             # raw/ and cleaned/ datasets (CSV via Git LFS)
├── models/                           # Saved .joblib model bundles (via Git LFS)
├── database/schema.sql               # Optional MySQL schema (prediction_logs, model_runs)
├── config/                           # database_config.example.py
├── reports/                          # EDA, model evaluation metrics, and SHAP outputs
├── tests/test_storage.py             # Storage and environment configuration tests
└── requirements.txt                  # Python dependencies
```

---

## Future Work

Planned improvements to increase forecast accuracy, analytics depth, and system reliability:

### More Accurate & Better-Validated Predictions

- **Demand forecasting improvements:** Add supported lagged sales features, test Linear Regression and naive last-value baselines, tune hyperparameters with chronological validation, and evaluate generalization on unseen stores to improve upon the current moderate Store Demand performance (`R² ~0.324`).
- **Crop yield & trend validation:** Train and evaluate a dedicated crop **yield** model alongside production, add historical state/district/crop/season comparisons, and validate or calibrate the post-hoc `yield_trend_factor` heuristic against holdout years to prevent double-counting with `year_start`.
- **Mandi price forecasting enhancements:** Add naive last-value and regression baselines, incorporate rolling-origin cross-validation, expose market-level granularity and price volatility indicators, and refresh historical data beyond 2023 once raw yearly datasets are available.
- **Inventory risk calibration:** Tune classification probability thresholds (beyond the default `0.5` cutoff) with a focus on recall/F1, check probability calibration, and align `-99` sentinel-to-`NaN` handling between `notebooks/04_inventory_eda.ipynb` and `src/preprocessing/pipelines.py`.

### Product, Engineering & Data Improvements

- **Store/product-level demand UI:** Expose `Store ID` and `Product ID` selection (using `predict_store_demand`) alongside historical sales charts instead of only averaging across all 100 pairs.
- **Live explainability in the app:** Surface per-module feature importance and SHAP insights directly inside the Streamlit pages rather than keeping them solely as offline `reports/shap/` artifacts.
- **Environment & artifact version alignment:** Reconcile the Python version requirement (`3.11+` vs. `3.9.6`), pin exact dependency versions in a lockfile, and align the `scikit-learn` runtime (`1.6.1`) with saved model artifacts (`1.8.0`) to eliminate version mismatch warnings and ensure clean-install reproducibility.
- **Automated ML, integration & UI test suite:** Expand testing beyond `tests/test_storage.py` to cover `src/prediction/predictor.py`, `src/integration/farmer_mandi.py`, target-leakage checks, artifact contracts, and automated Streamlit page smoke tests with CI checks.
- **Model run tracking & deeper integration:** Wire `save_model_run` into training workflows to populate `model_runs` with version metadata, establish a verified Product ID ↔ SKU mapping before attempting automated Store–Inventory joins, and evaluate a Level-2 multi-module meta-model only if an aligned historical dataset becomes available.
- **Production hardening (if deployed beyond local prototype):** Add user authentication, structured application logging, stricter input bounds validation, and safety-stock / lead-time modeling for replenishment planning.
