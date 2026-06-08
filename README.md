# harshit-binance-bot — Binance Futures Testnet Trading Bot

A Python CLI trading bot for **Binance Futures Testnet (USDT-M)** that supports Market, Limit, Stop-Market, and TWAP orders with structured logging and clean error handling.

---

## Project Structure

```
harshit-binance-bot/
├── bot/
│   ├── __init__.py
│   ├── client.py          # Binance REST API wrapper (signing, requests, errors)
│   ├── orders.py          # Order placement logic (market, limit, stop, twap)
│   ├── validators.py      # CLI input validation
│   └── logging_config.py  # Rotating file + console logging
├── cli.py                 # CLI entry point (argparse)
├── config.py              # API keys and settings
├── requirements.txt
├── logs/
│   └── bot.log            # Auto-generated log file
└── README.md
```

---

## Setup

### 1. Clone / download the project

```bash
git clone https://github.com/harshitkumar122/harshit-binance-bot.git
cd harshit-binance-bot
```

### 2. Install dependencies

```bash
pip install -r requirements.txt
```

### 3. Configure API keys

**Option A — edit `config.py` directly:**
```python
API_KEY    = "your_testnet_api_key"
API_SECRET = "your_testnet_api_secret"
SIMULATION_MODE = False   # False = real testnet calls
```

**Option B — environment variables (recommended):**
```bash
export BINANCE_API_KEY="your_testnet_api_key"
export BINANCE_API_SECRET="your_testnet_api_secret"
```

> Get free testnet credentials at: https://testnet.binancefuture.com

---

## How to Run

### Place a Market Order
```bash
python cli.py place --symbol BTCUSDT --side BUY --type MARKET --quantity 0.001
```

### Place a Limit Order
```bash
python cli.py place --symbol BTCUSDT --side SELL --type LIMIT --quantity 0.001 --price 108000
```

### Place a Stop-Market Order (Bonus)
```bash
python cli.py place --symbol BTCUSDT --side SELL --type STOP_MARKET --quantity 0.001 --stop-price 95000
```

### Execute a TWAP Order (Bonus)
```bash
python cli.py twap --symbol BTCUSDT --side BUY --quantity 0.005 --parts 5 --interval 5
```

### Dry Run (no API keys needed)
```bash
python cli.py place --symbol BTCUSDT --side BUY --type MARKET --quantity 0.001 --simulate
```

---

## Sample Output

```
====================================================
  ORDER REQUEST SUMMARY
====================================================
  Symbol     : BTCUSDT
  Side       : BUY
  Type       : MARKET
  Quantity   : 0.001
====================================================

  ORDER RESPONSE
----------------------------------------------------
  Order ID      : 3158240823
  Status        : FILLED
  Executed Qty  : 0.001
  Avg Price     : 103241.8
----------------------------------------------------

  ✅  Order placed successfully!
```

---

## Logging

All activity is logged to `logs/bot.log` (rotating, max 5 MB × 3 backups).

Each log line format:
```
2026-06-08 18:10:01 | INFO     | trading_bot.orders | Placing BUY MARKET order | symbol=BTCUSDT qty=0.001
```

---

## CLI Reference

```
python cli.py [--simulate] [--log-level DEBUG|INFO|WARNING|ERROR] <command> [options]

Commands:
  place   Place a single order
    --symbol     BTCUSDT         Trading pair (required)
    --side       BUY | SELL      Order side (required)
    --type       MARKET | LIMIT | STOP_MARKET  (required)
    --quantity   0.001           Order size (required)
    --price      108000          Limit price (required for LIMIT)
    --stop-price 95000           Stop price (required for STOP_MARKET)

  twap    Execute a TWAP order
    --symbol     BTCUSDT         Trading pair (required)
    --side       BUY | SELL      (required)
    --quantity   0.005           Total quantity (required)
    --parts      5               Number of slices (default 5)
    --interval   5               Seconds between slices (default 5)
```

---

## Assumptions

- Futures contract type: **USDT-M perpetual** (`/fapi/v1/order`)
- Default leverage: 1x (set in Binance testnet dashboard before running)
- TWAP slices use MARKET orders for guaranteed fill
- `--simulate` flag enables local dry-run mode without any API calls

---

## Author

**Harshit** — [github.com/harshitkumar122](https://github.com/harshitkumar122)
