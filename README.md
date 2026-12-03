# AgriLink 7 — Agricultural Decision Intelligence Platform

**AgriLink** is a local, prototype **machine-learning + Streamlit** platform for agricultural decision support. It combines **crop production**, **mandi prices**, **retail store demand**, and **inventory backorder risk**, then applies transparent rule-based integration. Predictions are historical-data estimates for human review—not guarantees, profit advice, or autonomous recommendations.

> **Start here:** read **`AGENTS.md`**, this `README.md`, **`PROGRESS.md`**, and **`TASKS.md`** before development. The future AI agent must also inspect relevant source code. Current verified state, known bugs, and exact next task are in `PROGRESS.md` / `TASKS.md`.

## Problem statement

Agricultural and agri-business decisions are split across field-production data, mandi price series, retail demand, and supply-chain inventory. Users need a consistent local way to estimate outcomes, inspect history, see model validation, and understand simple decision signals without assuming unverified links across datasets. AgriLink provides four independent models and two rule-based integrated workflows, while explicitly documenting data limitations.

## Objectives

1. **Farmer Intelligence:** estimate crop production in tonnes from state, district, crop, season, agricultural year, and cultivated area. The original objective also mentions yield; **yield model is not implemented**.
2. **Mandi Price Intelligence:** show monthly modal-price history and estimate next-month modal price (₹/quintal) by state/commodity with historical lag features.
3. **Store Demand Intelligence:** estimate units sold. Current app averages predictions across all **100 store–product pairs**; it does not expose a store/product-specific form. Current retail source is **synthetic**.
4. **Inventory Intelligence:** estimate `went_on_backorder` probability/risk from SKU-level supply-chain features. `sku` and `Validation` are not model features.
5. **Integrated intelligence (rule-based):**
   - Farmer + Mandi indicative gross value = predicted tonnes × **10 quintals/tonne** × predicted ₹/quintal. **Not profit / farmer income / causal proof.**
   - Store + Inventory independent demand + backorder risk + stock-gap planning estimate. **No verified Product ID/SKU join.**
   - No trained four-module meta-model currently.
6. **Optional persistence:** predictions can be saved to MySQL when explicitly configured; app predictions still work without DB. Credentials are loaded from the project `.env` automatically; missing or placeholder settings disable persistence without blocking predictions.

## Intended users

- BTech student/project owner and evaluators.
- Developers extending the local prototype.
- Farmers, agricultural advisors, mandi/market analysts, retail and inventory planners as **human decision-makers**.

**Not production-ready:** no authentication/authorization, no multi-user tenancy, no public API, no guaranteed accuracy, no automated decision execution. MySQL is optional and should not be exposed publicly.

## Key features

- Four trained **Random Forest scikit-learn pipelines** saved with **Joblib**.
- Farmer production estimator + state/district/crop/season/year/area selectors + `year_start` compatibility + current pre-existing `yield_trend_factor` heuristic.
- Mandi monthly history chart + latest price + next-month forecast + `lag_1` / `lag_3_mean`.
- Store-demand estimator + `predict_demand_any_store_product` average + current market/weather/holiday/season inputs.
- Inventory backorder probability + risk label + `predict_proba` + progress.
- **Integrated Intelligence** page with Integration 01 (Farmer+Mandi) and Integration 02 (Store+Inventory).
- **Overall Decision Dashboard** reads saved `all_metrics.json` + model R²/AUC + links; not a full analytics dashboard.
- Last-saved result in Streamlit session; optional MySQL `prediction_logs`.
- EDA + metrics + SHAP offline artifacts; `reports/`.
- Custom Streamlit theme and `app/components/ui.py`; ten reachable routes (overview + nine workspaces) in a full-width Antigravity-style top navigation bar and hero heading area with mouse-hover descriptions (no left sidebar space; Streamlit's native navigation remains a CSS fallback).
- Optional MySQL `model_runs` schema + `save_model_run`; **not currently called by app/training**.
- Cleaning scripts + notebooks + reproducible training commands. Raw data preserved. Git LFS.
- **Only one test module:** `tests/test_storage.py`, now **10 tests passing** (SQL storage + isolated credential-loading cases). No ML/UI unit-test framework.

## Actual technology stack

| Area | Technology |
|---|---|
| Language | Python; SQL |
| Web app | Streamlit multipage; `app/Home.py`; `app/pages/`; custom CSS `app/components/ui.py`; `.streamlit/config.toml` |
| Data | pandas, NumPy |
| ML | scikit-learn; RandomForestRegressor/Classifier; Pipeline; ColumnTransformer; SimpleImputer; OneHotEncoder; StandardScaler; Dummy baselines |
| Serialization | Joblib `.joblib`; Git LFS |
| Charts | Matplotlib; Seaborn; Plotly; Streamlit; offline SHAP |
| Explainability | SHAP (`src/explainability/run_shap.py`, `reports/shap/`) |
| DB | MySQL optional; SQLAlchemy; PyMySQL |
| Config | `.env` / `.env.example`; `config/database_config.example.py`; `.streamlit` |
| Dotenv | `python-dotenv`; `load_dotenv()` loads project `.env` at import; exported env vars win |
| Tests | `unittest` + temporary SQLite; isolated `.env` tests; browser + AppTest smoke checks documented below; no ML/UI unit-test framework |
| Packaging | `requirements.txt`; no lockfile; no CI/Docker |
| Version control | Git + Git LFS |

### Runtime and version notes

- **Documented requirement:** Python **3.11 or newer**.
- **Observed local environment:** `.venv` Python **3.9.6**, Streamlit **1.50.0**, pandas **2.3.3**, NumPy **2.0.2**, scikit-learn **1.6.1**, joblib **1.5.3**, SQLAlchemy **2.0.58**, PyMySQL **1.2.4**, python-dotenv **1.2.1**, SHAP **0.49.1**, Matplotlib **3.9.4**, Plotly **7.1.0**, Seaborn **0.13.2**.
- Current compile + model smoke checks passed in that local `.venv`, but **clean Python 3.11 install is not verified**. **Python version alignment is pending.**
- Model artifacts emit scikit-learn `InconsistentVersionWarning`: created with **1.8.0**, loaded with **1.6.1**. Inference smoke passed; no guarantee. `requirements.txt` uses `>=`, not exact pins.
- Current dependency list in `requirements.txt`: `streamlit>=1.36`, `pandas>=2.1`, `numpy>=1.26`, `scikit-learn>=1.4`, `joblib>=1.3`, `matplotlib>=3.8`, `seaborn>=0.13`, `plotly>=5.20`, `shap>=0.45`, `sqlalchemy>=2.0`, `pymysql>=1.1`, `python-dotenv>=1.0`.

## System architecture

```text
app/Home.py + app/pages/*                 Streamlit UI
app/components/ui.py                      theme/nav/cache/log/session
src/preprocessing/pipelines.py            raw → cleaned
notebooks/01–04                           EDA + cleaning
src/models/train_*.py                     Random Forest training
src/models/common.py                      split/preprocess/metrics/save
models/<module>/<module>.joblib           {"pipeline","features","target"}
src/prediction/predictor.py               Streamlit-free inference + math
src/integration/farmer_mandi.py           aliases + annual integrated CSV
src/database/*                            optional MySQL
database/schema.sql                       prediction_logs + model_runs
src/visualization + src/explainability    charts + offline SHAP
scripts/train_all.py                      train all four + all_metrics
scripts/run_mac.sh / run_windows.bat      rebuild + retrain + launch
```

**Data flow:** raw → cleaned → saved pipeline → app inference → session/optional DB. **Integration flow:** existing outputs + explicit formulas; no unverified cross-dataset joins. `src.prediction` has no Streamlit dependency. No REST API.

### Pages

The app has a redesigned product shell (`app/components/ui.py`, `app/components/charts.py`). Existing routes and business logic are preserved. Navigation has ten real routes arranged in a full-width top navigation bar with direct content-sized links (eliminating the left sidebar gutter and preventing link overlap), paired with a centered hero with an agriculture emblem on `Dashboard`. Streamlit's native page list stays intact as a CSS fallback when the custom top links fail to render. Model evaluation metrics are kept out of the user-facing UI so the app presents a clean product experience.

- `app/Home.py` — **Dashboard** (centered hero with agriculture emblem + CTAs, key agricultural/market/retail/inventory indicators, historical trends, recent forecasts, and operational insights).
- `app/pages/1_Farmer_Intelligence.py` — Farmer Intelligence (preserves `yield_trend_factor` + `year_start`).
- `app/pages/2_Mandi_Price_Intelligence.py` — Mandi Price Intelligence.
- `app/pages/3_Store_Demand_Intelligence.py` — Store Demand (100-pair average forecast).
- `app/pages/4_Inventory_Intelligence.py` — Inventory risk.
- `app/pages/5_Integrated_Intelligence.py` — Integrated Intelligence; both integrations.
- `app/pages/6_Crop_Intelligence.py` — Crop Intelligence (crop-level analytics over existing farmer data; no new model).
- `app/pages/7_AgriLink_Overall_Dashboard.py` — **Workspaces** (platform coverage summary + workspace directory + field-to-market workflow); filename retained for route stability.
- `app/pages/8_Reports.py` — Reports (regional crop production, mandi commodity price, and retail demand summaries with CSV downloads).
- `app/pages/9_Settings.py` — Settings (optional MySQL test; session; product info; no schema change; no auth).

Page `6_*`, `8_*`, `9_*` were added as functional pages; previously **no page 6**. Routes for existing pages are unchanged.

### Models and outputs

| Module | Artifact | Features (actual) | Target / output | Current saved holdout metrics |
|---|---|---|---|---|
| Farmer | `models/farmer/farmer.joblib` | `year_start`, `state_name`, `district_name`, `crop_name`, `season`, `area` | `production` tonnes | R² .7905517; MAE 337620.2209; RMSE 10438189.7807; baseline MAE 1819276.5908 |
| Mandi | `models/mandi/mandi.joblib` | `State`, `Commodity`, `year`, `month`, `lag_1`, `lag_3_mean` | `Modal_Price` next month ₹/quintal | R² .7438325; MAE 931.0738; RMSE 7188.6886; baseline MAE 3447.9477 |
| Demand | `models/demand/demand.joblib` | `year`,`month`,`dayofweek`,`Store ID`,`Product ID`,`Category`,`Region`,`Inventory Level`,`Units Ordered`,`Price`,`Discount`,`Competitor Pricing`,`Holiday/Promotion`,`Weather Condition`,`Seasonality` | `Units Sold` | R² .3242517; MAE 69.4180; RMSE 88.9765; baseline MAE 88.8081; moderate |
| Inventory | `models/inventory/inventory.joblib` | all columns except `went_on_backorder`,`sku`; `Validation` removed | `went_on_backorder` | accuracy .9275172; precision .6898396; recall .7107438; F1 .7001357; ROC-AUC .9513347; baseline accuracy .8809446 |

**Farmer `Total` season rows are retained in cleaned CSV but excluded from training.** Demand `Demand Forecast` is retained in cleaned CSV but excluded from features. `year` e.g. `"2001-2002"` converted to `year_start=2001`. No claim full baseline/hyperparameter validation. See `reports/model_evaluation/*`.

### Integration details

- `CROP_ALIASES`, `STATE_ALIASES`; `Commodity_key`/`State_key`; no invented match. Aliases not guarantee identical commodities.
- Farmer+Mandi saved `data/cleaned/integration/farmer_mandi_integrated.csv`, **240581 rows**, **67.05%** match, **32 states**, **62 crops**, **2001–2022**. July-June agricultural year; observation-weighted annual means; inner join.
- `indicative_gross_value(...)` = `max(0,production) * 10 * max(0,price)`. No safety stock/profit.
- `stock_gap(demand,stock,ordered)` returns `(available,gap)`, `available=max(0,stock+ordered)`, `gap=max(0,demand-available)`. Basic planning estimate. Integrated page can set `national_inv=stock`, not dataset join.
- **No verified Store Product ID↔inventory SKU mapping.** `src.prediction.predict_store_demand` helper exists but app uses `predict_demand_any_store_product`.
- **No Level 2 meta-model.** Only use if reliable aligned historical data + known target + validation, per `INTEGRATION_DESIGN.md` / `PROJECT_MASTER_INSTRUCTIONS.txt`.
- `yield_trend_factor` pre-existing applied in Farmer + Integrated pages; not saved in farmer pipeline; **not independently validated**. See known issues.

## Project folder structure

```text
AgriLink 7/
├── AGENTS.md / TASKS.md / PROGRESS.md / README.md
├── PROJECT_MASTER_INSTRUCTIONS.txt / PROJECT_STATUS.md / START_HERE.txt
├── INTEGRATION_DESIGN.md / MYSQL_SETUP.md / FIX_NOTES_V3.md
├── requirements.txt / .env.example / .env / .gitignore / .gitattributes
├── app/
│   ├── Home.py
│   ├── components/ui.py
│   └── pages/1_*.py ... 5_*.py, 7_*.py
├── src/
│   ├── preprocessing/pipelines.py
│   ├── models/common.py, train_farmer.py, train_mandi.py, train_demand.py, train_inventory.py
│   ├── prediction/predictor.py
│   ├── integration/farmer_mandi.py
│   ├── database/mysql.py, queries.py, records.py
│   ├── visualization/plots.py
│   └── explainability/run_shap.py
├── data/raw/farmer|mandi|demand|inventory       # immutable source
├── data/cleaned/farmer|mandi|demand|inventory   # generated + currently committed LFS
├── data/cleaned/integration/                    # integrated + mapping review
├── data/raw/mandi/                              # raw yearly CSVs absent; placeholder only
├── models/farmer|mandi|demand|inventory/*.joblib # Git LFS
├── notebooks/01_crop_production_eda.ipynb ... 04_inventory_eda.ipynb
├── database/schema.sql
├── config/database_config.example.py            # copy to database_config.py locally
├── config/database_config.py                    # optional local secret; not committed
├── .streamlit/config.toml
├── scripts/train_all.py, run_mac.sh, run_windows.bat
├── tests/test_storage.py
├── reports/eda/                                 # EDA
├── reports/model_evaluation/                    # metrics + validation
└── reports/shap/                                # SHAP outputs
```

`data/raw/mandi/PUT_MANDI_CSV_FILES_HERE.txt`; **raw mandi CSVs are not in repo**. Cleaned data can run app. `.env`, `.venv`, caches, secrets not committed. See `.gitignore`.

### Data status

| Dataset | Cleaned artifact | Verified size / notes |
|---|---|---|
| Farmer | `data/cleaned/farmer/crop_production_cleaned.csv` | **402102 rows**; 2001–02…2022–23; preserve raw; `Total` handling |
| Mandi | `data/cleaned/mandi/mandi_prices_monthly_cleaned.csv` | **461777 rows**; 2001–2023; no duplicate keys; **46174471** observation records; source raw absent |
| Demand | `data/cleaned/demand/store_demand_cleaned.csv` | **73100 rows**; synthetic; 5 stores/20 products/100 pairs; `Demand Forecast` not model input |
| Inventory | `data/cleaned/inventory/inventory_cleaned.csv` | **15243 rows**; `Validation`,`sku`,target handling |
| Integration | `data/cleaned/integration/farmer_mandi_integrated.csv` | **240581**; no fabricated joins |

**Discrepancy:** `PROJECT_STATUS.md` / EDA report **427242** + **64026496**; current artifact **461777** + **46174471**. `PROJECT_MASTER_INSTRUCTIONS.txt` mentions other raw versions (e.g. 24,084,000 / 2021–2025) and original schema counts; those are not current implementation facts. See `TASKS.md`.

### Original raw data and mandi download

- Raw `data/raw/farmer/crop-wise-area-production-yield.csv`, `data/raw/demand/retail_store_inventory.csv`, `data/raw/inventory/train.csv` present. **Do not overwrite.**
- Mandi raw yearly `2001.csv` … `2023.csv` **not present**; app/training for cleaned mandi can use committed cleaned artifact. Rebuilding mandi with `src.preprocessing.mandi_clean_chunks` or `scripts/run_*` requires all 23 raw files.
- `README` historically says download link `<ADD YOUR DATASET LINK HERE>`; **no verified external URL is provided**. `START_HERE` mentions companion ZIPs; `PROJECT_STATUS` mentions 5.4GB raw archives; current repo has placeholder only. Not verified. `data/raw/mandi` raw rebuild remains blocked without source.
- Demand source synthetic per existing docs. No invented data.

## Installation

### Prerequisites

- Git; **Git LFS** (`git lfs install` once).
- Python environment; **repo says Python 3.11+**; observed local `.venv` 3.9.6 (not clean-room verified).
- **No package installation was performed for this documentation task.**

### Clone / LFS / environment

```bash
git clone <your-repo-url> "AgriLink 7"
cd "AgriLink 7"
git lfs install
git lfs pull

python3 -m venv .venv
source .venv/bin/activate          # macOS/Linux
# Windows PowerShell: .venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
```

If already cloned and large files are tiny LFS pointers, run `git lfs pull`. **All `*.csv` and `.joblib` are LFS per `.gitattributes`.**

### Existing local project

```bash
source .venv/bin/activate
# confirm artifacts; do not modify for docs
python -m unittest tests.test_storage
streamlit run app/Home.py
```

No need to re-run preprocessing/training to use committed cleaned data + models. **Rebuilding overwrites generated outputs; obtain raw mandi first; not a read-only operation.**

### Environment setup

**Do not commit secrets.** `.env`, `config/database_config.py`, `.streamlit/secrets.toml`, `.venv`, `__pycache__` ignored. `.env.example` safe template; `config/database_config.example.py` safe template. Do not read/print actual secrets. Never commit `.env`.

MySQL is **optional**. `src.database.mysql` calls `load_dotenv()` on the project `.env` at import time; **exported environment variables take precedence over `.env`**. A local `config/database_config.py` is still accepted as a legacy fallback when neither source supplies a value. Credential values are never printed, logged, or shown in the app.

Safe `.env` / process environment names (**no values shown**):

| Variable | Default in `get_settings` | Required for DB? |
|---|---|---|
| `MYSQL_HOST` | `localhost` | non-empty DB host |
| `MYSQL_PORT` | `3306` | integer, 1–65535 |
| `MYSQL_USER` | `root` | non-empty local DB user |
| `MYSQL_PASSWORD` | `""` | **non-empty local secret; never commit** |
| `MYSQL_DATABASE` | `agrilink` | non-empty DB name |

`.env.example` and the config example contain safe placeholders only. `is_configured()` now requires all five settings to be usable and rejects both empty and placeholder passwords; when it is false, no DB write is attempted. The Settings page reports only the **names** of missing/placeholder variables. With no credentials, predictions still run and the session fallback is used.

### Streamlit configuration

`.streamlit/config.toml`: theme primary `#5EBE97`, background `#071D16`, secondary `#0E3B2E`, text `#D6F7E8`, sans serif; headless true; `runOnSave=true`; minimal toolbar; `showErrorDetails=false`.

## Database setup (optional MySQL)

MySQL is not required. `app.components.ui.log_prediction` session fallback works without DB.

1. Start local MySQL. 2. Create schema; 3. configure locally; 4. restart Streamlit; 5. test connection; 6. make prediction and verify `prediction_logs` **only if saved**.

```bash
mysql -u <user> -p < database/schema.sql
```

or MySQL Workbench → open `database/schema.sql` → Execute. Do not put real password in command history/docs; `mysql -p` prompts.

Schema `database/schema.sql`:

```sql
CREATE DATABASE IF NOT EXISTS agrilink ...;
CREATE TABLE IF NOT EXISTS model_runs(...);
CREATE TABLE IF NOT EXISTS prediction_logs(...);
```

Actual tables only:

- `model_runs(run_id, module_name, model_name, metrics_json JSON, created_at TIMESTAMP, KEY idx_model_module_time)`.
- `prediction_logs(prediction_id, module_name, input_json JSON, prediction_json JSON, created_at TIMESTAMP, KEY idx_prediction_module_time)`.

No user/domain/raw-data tables; no migrations. **No silent schema changes.** `SAVE_MODEL_RUN` exists; no app/training call verified. `save_prediction` inserts `module_name`, `input_json`, `prediction_json`. `LATEST...` newest first. `save_prediction` / `save_model_run` JSON `default=str`. A live connection test using the locally configured `.env` succeeded on 2026-11-26 (no values read or displayed); table contents beyond `SELECT 1` were not inspected. See `MYSQL_SETUP.md`.

On **Settings** (or Home → **Database connection · MySQL**), click **Test MySQL connection**. Success = `SELECT 1`. Failures are reported without driver details or credential values: missing settings name the variables, and access denial points to the `MYSQL_*` variables. No DB → predictions still run.

## How to run application

```bash
source .venv/bin/activate
streamlit run app/Home.py
```

Open http://localhost:8501. Keep terminal running. Home + pages. Use `mkdocs`? No.

Windows `.venv\Scripts\activate`. `scripts/run_mac.sh` **not just app launch**.

### Convenience scripts — warning: rebuild/retrain

```bash
bash scripts/run_mac.sh
# Windows: scripts\run_windows.bat
```

They create venv, install requirements, **`python -m src.preprocessing.pipelines`**, **`python -m scripts.train_all`**, **`python -m src.integration.farmer_mandi`**, then app. Requires raw **mandi all 23 files**; currently absent. They overwrite generated cleaned/models/integration outputs. Not read-only. For app only use `streamlit run`. Not verified.

## Training / preprocessing / reproducibility

```bash
# raw→cleaned; reads all raw mandi 2001–2023 if called; overwrites generated outputs
python -m src.preprocessing.pipelines

# train all four; writes artifacts + reports/model_evaluation/all_metrics.json
python -m scripts.train_all

# individual
python -m src.models.train_farmer
python -m src.models.train_mandi
python -m src.models.train_demand
python -m src.models.train_inventory

# integrated farmer+mandi + mapping review
python -m src.integration.farmer_mandi

# offline SHAP all four
python -m src.explainability.run_shap
```

Notebooks `01–04` in numeric order for rebuilding; raw mandi absent skips notebook 02 raw cells but EDA uses cleaned. Source no raw deletion.

Current pipeline details: chronological 80/20; `RandomForest` `n_estimators=80/45/80/100`, etc.; no hyperparameter tuning; no app explicit test; see `src.models`. No full retraining run in this inspection. **No naive baseline/Linear Regression currently**.

## How to run tests

```bash
source .venv/bin/activate
python -m unittest tests.test_storage
# syntax
python -m compileall app src scripts tests config
```

`tests/test_storage.py` uses SQLite in memory; credential-loading cases write synthetic values to a temporary `.env` and never touch the real one. **Current result: 10 passed / 0 failed.** `compileall` passed.

Additional verification performed 2026-11-26:

- Real browser (headless Chromium via CDP): all ten routes render with no exceptions; ten sidebar links and ten in-page nav links visible; four plotly charts on Home.
- Streamlit `AppTest` with the real saved models: all five prediction workflows (Farmer, Mandi, Store Demand, Inventory, both integrations) produced output with no exceptions or errors; MySQL persistence disabled during these runs.
- `AppTest` Settings checks: off/configured/access-denied states show only safe messages; simulated database failure during a Farmer prediction still produced a prediction and session fallback.
- Live `SELECT 1` with the configured `.env` succeeded. No values were read or printed.

No formal ML/UI test suite or `pytest` config; `InconsistentVersionWarning` remains for saved artifacts. See `TASKS.md` / `PROGRESS.md`.

## Current implementation status

### Implemented + verified

- Four cleaned datasets + integrated CSV + EDA + metrics + SHAP artifacts.
- Four joblib Random Forest pipelines + saved holdout metrics + manual inference smoke.
- Streamlit app + custom UI + ten routes + two integrations + session/optional DB; navigation verified in a browser.
- `src.prediction`, `src.integration`, `src.preprocessing`, `src.models`, `src.database`, `src.visualization`, `src.explainability`.
- Optional MySQL schema + SQL + `save_prediction` + `get_latest_predictions` + `test_connection` + `save_model_run`.
- Git LFS + ignore secrets + scripts + docs + one storage test module + pre-existing `FIX_NOTES_V3` hotfix.

### Partial / not complete

- Farmer **yield** objective; historical comparison incomplete; `yield_trend_factor` unvalidated pre-existing.
- Mandi no market selector; no naive baseline; raw source absent; latest data 2023.
- Demand synthetic; **R² .3243 moderate**; no store/product selector; no historical sales UI; no naive baseline; no stock optimization.
- Inventory no calibration/threshold tuning; no important-feature UI; no verified join; sentinel parity review.
- Integration no causal claim; no profit; no verified SKU; no meta-model; no safety stock/lead time.
- DB config fixed and live `SELECT 1` verified; `model_runs` still not called and no migrations.
- No formal E2E/ML/integration test suite; no clean reproducibility; no lock/CI; no production hardening.
- Python/ML version mismatch; docs inconsistencies.

### Known limitations / honest caveats

- Estimates not guarantees; historical performance not production accuracy. Farmer gross value not profit; association not causation. Stock gap not optimized.
- Demand synthetic; inventory actual class imbalance; no verified product/SKU link; live DB connection verified but persistence remains optional.
- No auth; local prototype. `.env` secrets user-managed.
- Raw mandi not included; original dataset link placeholder; no verified external source.
- Current working tree has pre-existing source changes; inspect before editing. `PROJECT_STATUS` old environment notes.
- Unknown/unverified items explicitly in `PROGRESS.md`.

### Planning documents vs actual implementation

`PROJECT_MASTER_INSTRUCTIONS.txt` is **original objective/process**, not proof. It proposes yield, baselines, tuning, full DB domain tables, MySQL tables, full integration, production hardening, etc. Current code differs. `PROJECT_STATUS.md`, `MYSQL_SETUP.md`, `START_HERE.txt` have stale details. `INTEGRATION_DESIGN.md` accurately says rule-based current integration. `FIX_NOTES_V3` `year` fix present. **Current artifacts + code are source of truth.** See `TASKS.md`.

## Future development roadmap

### P0 Critical

1. ~~**P0-01** Fix `src.database.mysql.is_configured()`, `.env`/precedence, no-DB attempt, storage test 7/7.~~ **Completed 2026-11-26 (10/10 tests, live `SELECT 1` verified).**
2. **P0-02** Python 3.11+ vs local 3.9.6; dependency pin/lock; scikit-learn 1.6.1 vs artifact 1.8.0; clean install + smoke. **Current highest-priority task.**

### P1 High

3. Formal Streamlit E2E suite; missing-artifact paths; keep the completed browser smoke as evidence only.
4. ML/integration/data tests + no-leakage + artifact contract.
5. Validate `yield_trend_factor` / possible double counting; approved behavior.
6. Optional `model_runs` + versioning; no silent schema.

### P2 Medium

7. Yield model + historical comparisons.
8. Naive + Linear Regression baselines; hyperparameter validation; improve Demand with supported lags.
9. Store/product demand + historical sales + trends + unseen-store evaluation.
10. Rich dashboard + SHAP UI.
11. Raw mandi source + docs reconciliation + inventory sentinel parity.
12. CI + packaging.

### P3 Low / optional

13. Wording/nav; only verified SKU mapping; safety stock/lead time; production auth/API/logging; **Level 2 meta-model only if reliable aligned data + approval**.

Detailed completion criteria `TASKS.md`.

## Development / agent handover

For any AI coding agent:

1. **Read `AGENTS.md`, `README.md`, `PROGRESS.md`, `TASKS.md`.**
2. **Inspect relevant code + tests + data columns + `git status`.**
3. **Do not invent features/metrics; verify.**
4. Preserve working code/raw data/models/config; no unrelated changes; no secrets; no dependency additions; no silent schema changes; ask if unclear/destructive.
5. Follow existing architecture; no unnecessary replacement.
6. Documentation-only tasks must not modify app source/data/models/config/DB.
7. **Test important changes; report errors/incomplete honestly.**
8. **Update `TASKS.md` + `PROGRESS.md` + relevant README after meaningful work.** Keep `AGENTS.md` rules stable.
9. Current highest-priority next task **P0-02** (Python / dependency / artifact version reconciliation). Re-run `python -m unittest tests.test_storage` and `python -m compileall app src scripts tests config` before further changes. Do not read `.env`.

## Original notes preserved / sources

- App brand/title **AgriLink**, project **AgriLink 7**.
- Four modules + two integrated workspaces; original master says six workspaces + dashboard.
- MySQL optional; schema `agrilink`; two tables.
- `app.components.ui.year_note`: train 2001–2022; not trend.
- `Farmer × price` gross = tonnes ×10×price.
- Store-demand synthetic; no verified key; no automatic join.
- Predictions not guarantees.
- Git LFS `git lfs install` + `git lfs pull`.
- No raw mandi requirement to **run app**, but required to **rebuild**.

Original docs preserved; history not rewritten. No secrets added.
