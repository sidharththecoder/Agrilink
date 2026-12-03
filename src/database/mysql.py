"""Optional MySQL storage for AgriLink.

The app works without MySQL. Credentials are read from the process environment,
from a local ``config/database_config.py`` (if present), and from the project
``.env`` file loaded with python-dotenv. No credential value is ever logged or
printed: configuration errors name only the missing/invalid variables.

Precedence, highest first:
    1. process environment variables (including values loaded from ``.env``)
    2. ``config/database_config.py`` (optional local override)
    3. documented defaults

The database schema is never changed by this module.
"""
import json
import os
from pathlib import Path

from dotenv import load_dotenv
from sqlalchemy import create_engine, text
from sqlalchemy.engine import URL

from src.database.queries import LATEST_PREDICTIONS, SAVE_MODEL_RUN, SAVE_PREDICTION
from src.database.records import rows_to_predictions

ROOT = Path(__file__).resolve().parents[2]
ENV_PATH = ROOT / ".env"

# Placeholder values shipped in .env.example / database_config.example.py must
# never be mistaken for real credentials.
PLACEHOLDER_PASSWORDS = {"your_password_here", "your_mysql_password"}
ENV_NAMES = ("MYSQL_HOST", "MYSQL_PORT", "MYSQL_USER", "MYSQL_PASSWORD", "MYSQL_DATABASE")
DEFAULTS = {
    "MYSQL_HOST": "localhost",
    "MYSQL_PORT": 3306,
    "MYSQL_USER": "root",
    "MYSQL_PASSWORD": "",
    "MYSQL_DATABASE": "agrilink",
}


def load_environment():
    """Load the project ``.env`` without overriding already exported variables."""
    load_dotenv(dotenv_path=ENV_PATH, override=False)


load_environment()


def _load_config_module():
    """Return the optional local config module, or None when it is not present."""
    try:
        from config import database_config as cfg
    except ImportError:
        return None
    return cfg


def get_settings():
    """Read connection settings using the documented precedence.

    Only the values are private; this function must never be printed or logged.
    An invalid port is returned as ``None`` so ``missing_settings`` can report
    ``MYSQL_PORT`` by name instead of raising an opaque conversion error.
    """
    cfg = _load_config_module()

    def pick(name):
        value = os.getenv(name)
        if value is not None and str(value).strip():
            return value
        if cfg is not None and hasattr(cfg, name):
            return getattr(cfg, name)
        return DEFAULTS[name]

    raw_port = pick("MYSQL_PORT")
    try:
        port = int(raw_port)
    except (TypeError, ValueError):
        port = None

    return {
        "host": str(pick("MYSQL_HOST") or ""),
        "port": port,
        "user": str(pick("MYSQL_USER") or ""),
        "password": str(pick("MYSQL_PASSWORD") or ""),
        "database": str(pick("MYSQL_DATABASE") or ""),
    }


def missing_settings():
    """Return the *names* of missing, placeholder or invalid settings.

    No values are included, so this is safe to display in the UI.
    """
    s = get_settings()
    missing = []
    if not s["host"]:
        missing.append("MYSQL_HOST")
    if s["port"] is None or not (1 <= s["port"] <= 65535):
        missing.append("MYSQL_PORT")
    if not s["user"]:
        missing.append("MYSQL_USER")
    if not s["password"] or s["password"].strip() in PLACEHOLDER_PASSWORDS:
        missing.append("MYSQL_PASSWORD")
    if not s["database"]:
        missing.append("MYSQL_DATABASE")
    return missing


def is_configured():
    """True only when every required setting has a usable value."""
    return not missing_settings()


def _require_settings():
    """Return settings or raise a configuration error naming only variables."""
    missing = missing_settings()
    if missing:
        raise RuntimeError(
            "MySQL is not configured. Missing or placeholder values for: " + ", ".join(missing)
        )
    return get_settings()


def get_engine():
    """Create an engine only after configuration has been validated."""
    s = _require_settings()
    url = URL.create(
        "mysql+pymysql",
        username=s["user"],
        password=s["password"],
        host=s["host"],
        port=s["port"],
        database=s["database"],
    )
    return create_engine(url, pool_pre_ping=True, connect_args={"connect_timeout": 3})


def save_prediction(module_name, inputs, prediction):
    """Insert one prediction row into the existing ``prediction_logs`` table."""
    with get_engine().begin() as conn:
        conn.execute(text(SAVE_PREDICTION), {
            "module_name": module_name,
            "input_json": json.dumps(inputs, default=str),
            "prediction_json": json.dumps(prediction, default=str),
        })


def save_model_run(module_name, model_name, metrics):
    """Insert one row into the existing ``model_runs`` table."""
    with get_engine().begin() as conn:
        conn.execute(text(SAVE_MODEL_RUN), {
            "module_name": module_name,
            "model_name": model_name,
            "metrics_json": json.dumps(metrics, default=str),
        })


def get_latest_predictions(module_name, limit=1):
    """Most recent saved predictions for a module. Returns [] if MySQL is off or unreachable."""
    if not is_configured():
        return []
    try:
        with get_engine().connect() as conn:
            result = conn.execute(text(LATEST_PREDICTIONS), {"module_name": module_name, "limit": int(limit)})
            return rows_to_predictions(result.mappings().all())
    except Exception:
        return []


def test_connection():
    """Run ``SELECT 1``; raises a clear error when credentials are missing."""
    with get_engine().connect() as conn:
        return conn.execute(text("SELECT 1")).scalar() == 1
