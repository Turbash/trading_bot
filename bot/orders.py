from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timezone
from typing import Any

from bot.client import BinanceFuturesClient


@dataclass
class OrderRequest:
    symbol: str
    side: str
    order_type: str
    quantity: float
    price: float | None = None
    recv_window: int = 5000


def place_order(client: BinanceFuturesClient, order: OrderRequest) -> dict[str, Any]:
    return client.place_order(
        symbol=order.symbol,
        side=order.side,
        order_type=order.order_type,
        quantity=order.quantity,
        price=order.price,
        recv_window=order.recv_window,
    )


def build_dry_run_response(order: OrderRequest) -> dict[str, Any]:
    now_ms = int(datetime.now(tz=timezone.utc).timestamp() * 1000)

    if order.order_type == "MARKET":
        return {
            "orderId": 900000001,
            "symbol": order.symbol,
            "status": "FILLED",
            "type": "MARKET",
            "side": order.side,
            "executedQty": str(order.quantity),
            "avgPrice": "64000.12",
            "updateTime": now_ms,
        }

    return {
        "orderId": 900000002,
        "symbol": order.symbol,
        "status": "NEW",
        "type": "LIMIT",
        "side": order.side,
        "executedQty": "0",
        "price": str(order.price),
        "avgPrice": "0.0",
        "updateTime": now_ms,
    }


def extract_avg_price(response: dict[str, Any]) -> str | None:
    avg_price = response.get("avgPrice")
    if avg_price not in (None, "", "0", "0.0"):
        return str(avg_price)

    executed_qty = response.get("executedQty")
    cum_quote = response.get("cumQuote") or response.get("cumQuoteQty")

    try:
        if executed_qty is not None and cum_quote is not None:
            qty = float(executed_qty)
            quote = float(cum_quote)
            if qty > 0:
                return f"{quote / qty:.8f}"
    except (TypeError, ValueError):
        return None

    return None
