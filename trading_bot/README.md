# Binance Futures Testnet Trading Bot

A Python CLI trading bot for placing orders on Binance Futures Testnet (USDT-M). Supports MARKET, LIMIT, and STOP_MARKET orders with structured logging and input validation.

---

## Project Structure

```
trading_bot/
├── bot/
│   ├── __init__.py
│   ├── client.py          # Binance REST API client wrapper
│   ├── orders.py          # Order placement logic and response formatting
│   ├── validators.py      # Input validation
│   └── logging_config.py  # Logging setup (file + console)
├── logs/
│   └── trading_bot.log    # Log output (auto-created on first run)
├── cli.py                 # CLI entry point (argparse)
├── .env.example           # Environment variable template
├── requirements.txt
└── README.md
```

---

## Setup

### 1. Register on Binance Futures Testnet

1. Go to [https://testnet.binancefuture.com](https://testnet.binancefuture.com)
2. Create an account and log in
3. Navigate to **API Management** and generate a new API key pair
4. Copy your **API Key** and **Secret Key**

### 2. Clone and Install

```bash
git clone <your-repo-url>
cd trading_bot

python -m venv venv
source venv/bin/activate        # On Windows: venv\Scripts\activate

pip install -r requirements.txt
```

### 3. Configure Credentials

```bash
cp .env.example .env
```

Edit `.env` and fill in your testnet credentials:

```
BINANCE_API_KEY=your_testnet_api_key_here
BINANCE_API_SECRET=your_testnet_api_secret_here
```

---

## How to Run

### General Syntax

```bash
python cli.py --symbol SYMBOL --side BUY|SELL --type MARKET|LIMIT|STOP_MARKET --quantity QTY [--price PRICE] [--stop-price STOP_PRICE]
```

### Place a MARKET Order

```bash
# Buy 0.001 BTC at market price
python cli.py --symbol BTCUSDT --side BUY --type MARKET --quantity 0.001

# Sell 0.01 ETH at market price
python cli.py --symbol ETHUSDT --side SELL --type MARKET --quantity 0.01
```

### Place a LIMIT Order

```bash
# Buy 0.001 BTC with a limit price of 40000
python cli.py --symbol BTCUSDT --side BUY --type LIMIT --quantity 0.001 --price 40000

# Sell 0.05 ETH with a limit price of 2250
python cli.py --symbol ETHUSDT --side SELL --type LIMIT --quantity 0.05 --price 2250.00
```

### Place a STOP_MARKET Order (Bonus)

```bash
# Sell 0.001 BTC if price drops to 41500
python cli.py --symbol BTCUSDT --side SELL --type STOP_MARKET --quantity 0.001 --stop-price 41500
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

====================================================
           ORDER RESPONSE SUMMARY
====================================================
  Order ID       : 4056791823
  Client Order ID: x-Cb7ytekJbc8f3f83e1e4
  Symbol         : BTCUSDT
  Side           : BUY
  Type           : MARKET
  Status         : FILLED
  Executed Qty   : 0.001
  Avg Price      : 42318.50
====================================================

[SUCCESS] Order placed successfully.
```

---

## Logging

All logs are written to `logs/trading_bot.log`.

- **File handler**: `DEBUG` level — captures all API requests, responses, and errors
- **Console handler**: `INFO` level — shows key events without noise
- Signatures are masked in logs (`***`) for security

---

## Assumptions

- Testnet base URL is always `https://testnet.binancefuture.com`
- All orders use the USDT-M perpetual futures market
- LIMIT orders default to `timeInForce=GTC` (Good Till Cancelled)
- Quantity and price precision must be compatible with the symbol's exchange rules (no auto-rounding is applied)
- API credentials are loaded from a `.env` file in the project root or from environment variables

---

## Requirements

- Python 3.8+
- `requests` — HTTP client for REST API calls
- `python-dotenv` — loads `.env` credentials
