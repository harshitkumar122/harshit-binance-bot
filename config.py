# config.py — Binance Futures Testnet Configuration

import os

# ── API Credentials ────────────────────────────────────────────────────────────
# Set via environment variables (recommended) or edit directly for testing.
API_KEY    = os.getenv("BINANCE_API_KEY",    "G54fTX5dttaQXc2T66dwGkSvdRqEG2TQXiZO4wjVfMR1Kl6b5UGoK0wbO25RAG0Y")
API_SECRET = os.getenv("BINANCE_API_SECRET", "UxrgEsdJnJC6pPYksSFPiPUS8MODFYEZG5xXfXrS3wxWNIK0O2Il6144xo7KI2At")
# ── Testnet Base URL ───────────────────────────────────────────────────────────
BASE_URL = "https://demo-fapi.binance.com"

# ── Defaults ───────────────────────────────────────────────────────────────────
DEFAULT_SYMBOL   = "BTCUSDT"
DEFAULT_QUANTITY = 0.001
DEFAULT_LEVERAGE = 1

# ── Mode ───────────────────────────────────────────────────────────────────────
# False  →  real Binance Futures Testnet API calls
# True   →  local simulation (no network required)
SIMULATION_MODE = False
