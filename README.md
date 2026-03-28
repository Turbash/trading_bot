# Binance Futures Testnet Trading Bot (Python)

This is a small CLI trading bot for Binance USDT-M Futures Testnet.
It supports placing MARKET and LIMIT orders (BUY/SELL), validates user input, and logs API activity and errors.

I built it with direct REST calls using requests, with Binance HMAC SHA256 signing.

## What this covers

- Python 3.x CLI app
- Order types: MARKET, LIMIT
- Sides: BUY, SELL
- Input validation for symbol, side, type, quantity, and LIMIT price
- Clean structure (client layer, order layer, CLI layer)
- Logging to file for requests, responses, and errors
- Exception handling for validation, API, and network failures

## Project layout

trading_bot/
  bot/
    __init__.py
    client.py
    exceptions.py
    logging_config.py
    orders.py
    validators.py
  logs/
    market_order.log
    limit_order.log
  cli.py
  requirements.txt
  .env.example
  README.md

## Setup

1. Go to project folder.
2. Create and activate virtual environment.
3. Install dependencies.
4. Add Binance Testnet credentials.

Windows PowerShell commands:

python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt

Credentials options:

Option 1: set environment variables

$env:BINANCE_API_KEY="your_key"
$env:BINANCE_API_SECRET="your_secret"

Option 2: create a .env file from .env.example

BINANCE_API_KEY=your_key
BINANCE_API_SECRET=your_secret

Base URL used by default:

https://testnet.binancefuture.com

## Usage

General command:

python cli.py --symbol SYMBOL --side BUY|SELL --type MARKET|LIMIT --quantity QTY --price PRICE_FOR_LIMIT

MARKET example:

python cli.py --symbol BTCUSDT --side BUY --type MARKET --quantity 0.001

LIMIT example:

python cli.py --symbol BTCUSDT --side SELL --type LIMIT --quantity 0.001 --price 80000

Useful optional args:

- --log-file logs/custom.log
- --recv-window 5000
- --timeout 10
- --dry-run

## CLI output

The CLI prints:

- Order request summary
- Order response details (orderId, status, executedQty, avgPrice if available)
- Final success/failure message

## Logging

Logs include:

- Request summary
- API request metadata
- API response body and status
- Validation/API/network/unexpected errors

Default behavior writes logs to the path you pass with --log-file.

## Included logs

- logs/01_market_buy_real.log (real MARKET BUY success)
- logs/02_limit_sell_real.log (real LIMIT SELL success)
- logs/03_invalid_side_validation.log (validation failure)
- logs/04_limit_missing_price_validation.log (validation failure)

This gives a clean test pack showing both successful order placement and input validation handling.

## Assumptions

- USDT-M symbols are used (for example, BTCUSDT)
- LIMIT orders are placed with GTC timeInForce
- Futures is enabled on the testnet account

## Notes

- If Binance rejects price/quantity precision, use symbol tick size and step size from exchange info
- This project focuses on order placement flow and clean structure, not strategy logic
