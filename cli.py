from __future__ import annotations

import argparse
import logging
import os
import sys

from dotenv import load_dotenv

from bot.client import BinanceFuturesClient
from bot.exceptions import APIError, NetworkError, ValidationError
from bot.logging_config import configure_logging
from bot.orders import OrderRequest, build_dry_run_response, extract_avg_price, place_order
from bot.validators import (
    validate_order_type,
    validate_price,
    validate_quantity,
    validate_side,
    validate_symbol,
)

logger = logging.getLogger(__name__)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Place Binance Futures Testnet orders")
    parser.add_argument("--symbol", required=True, help="Trading symbol, e.g., BTCUSDT")
    parser.add_argument("--side", required=True, help="Order side: BUY or SELL")
    parser.add_argument("--type", dest="order_type", required=True, help="Order type: MARKET or LIMIT")
    parser.add_argument("--quantity", required=True, type=float, help="Order quantity")
    parser.add_argument("--price", type=float, help="Price (required for LIMIT)")
    parser.add_argument("--api-key", help="Binance Futures Testnet API key")
    parser.add_argument("--api-secret", help="Binance Futures Testnet API secret")
    parser.add_argument(
        "--base-url",
        default="https://testnet.binancefuture.com",
        help="Binance Futures Testnet base URL",
    )
    parser.add_argument("--recv-window", type=int, default=5000, help="Binance recvWindow in milliseconds")
    parser.add_argument("--timeout", type=float, default=10.0, help="HTTP timeout in seconds")
    parser.add_argument("--log-file", default="logs/trading_bot.log", help="Path for log file")
    parser.add_argument("--dry-run", action="store_true", help="Do not call Binance API; simulate order response")
    return parser


def print_order_summary(order: OrderRequest) -> None:
    print("\nOrder Request Summary")
    print("---------------------")
    print(f"Symbol     : {order.symbol}")
    print(f"Side       : {order.side}")
    print(f"Type       : {order.order_type}")
    print(f"Quantity   : {order.quantity}")
    print(f"Price      : {order.price if order.price is not None else 'N/A'}")


def print_order_response(response: dict) -> None:
    avg_price = extract_avg_price(response)

    print("\nOrder Response Details")
    print("----------------------")
    print(f"orderId    : {response.get('orderId', 'N/A')}")
    print(f"status     : {response.get('status', 'N/A')}")
    print(f"executedQty: {response.get('executedQty', 'N/A')}")
    print(f"avgPrice   : {avg_price if avg_price is not None else 'N/A'}")


def run() -> int:
    load_dotenv()
    parser = build_parser()
    args = parser.parse_args()

    configure_logging(log_file=args.log_file)

    try:
        symbol = validate_symbol(args.symbol)
        side = validate_side(args.side)
        order_type = validate_order_type(args.order_type)
        quantity = validate_quantity(args.quantity)
        price = validate_price(args.price, order_type)

        order = OrderRequest(
            symbol=symbol,
            side=side,
            order_type=order_type,
            quantity=quantity,
            price=price,
            recv_window=args.recv_window,
        )

        print_order_summary(order)
        logger.info("order_summary %s", order)

        if args.dry_run:
            response = build_dry_run_response(order)
            logger.info("dry_run_response %s", response)
            print_order_response(response)
            print("\nSUCCESS: Dry-run completed. No real API request was made.")
            return 0

        api_key = args.api_key or os.getenv("BINANCE_API_KEY")
        api_secret = args.api_secret or os.getenv("BINANCE_API_SECRET")

        if not api_key or not api_secret:
            raise ValidationError(
                "API credentials are missing. Provide --api-key/--api-secret or set BINANCE_API_KEY and BINANCE_API_SECRET"
            )

        client = BinanceFuturesClient(
            api_key=api_key,
            api_secret=api_secret,
            base_url=args.base_url,
            timeout=args.timeout,
        )

        response = place_order(client, order)
        print_order_response(response)
        print("\nSUCCESS: Order placed successfully.")
        return 0

    except ValidationError as exc:
        logger.error("validation_error %s", exc)
        print(f"\nFAILURE: Validation error: {exc}")
        return 2
    except APIError as exc:
        logger.error("api_error status=%s code=%s message=%s", exc.status_code, exc.code, exc)
        print(f"\nFAILURE: Binance API error: {exc} (status={exc.status_code}, code={exc.code})")
        return 3
    except NetworkError as exc:
        logger.error("network_error %s", exc)
        print(f"\nFAILURE: Network error: {exc}")
        return 4
    except KeyboardInterrupt:
        logger.warning("execution_interrupted")
        print("\nFAILURE: Execution interrupted by user.")
        return 130
    except Exception as exc:  # pragma: no cover
        logger.exception("unexpected_error")
        print(f"\nFAILURE: Unexpected error: {exc}")
        return 1


if __name__ == "__main__":
    sys.exit(run())
