from __future__ import annotations

from bot.exceptions import ValidationError

_ALLOWED_SIDES = {"BUY", "SELL"}
_ALLOWED_ORDER_TYPES = {"MARKET", "LIMIT"}


def validate_symbol(symbol: str) -> str:
    if not symbol or not symbol.strip():
        raise ValidationError("symbol is required")

    normalized = symbol.strip().upper()
    if not normalized.isalnum() or len(normalized) < 6:
        raise ValidationError("symbol must be alphanumeric and look like BTCUSDT")

    if not normalized.endswith("USDT"):
        raise ValidationError("only USDT-M symbols are supported, e.g. BTCUSDT")

    return normalized


def validate_side(side: str) -> str:
    if side is None:
        raise ValidationError("side is required")

    normalized = side.strip().upper()
    if normalized not in _ALLOWED_SIDES:
        raise ValidationError("side must be BUY or SELL")

    return normalized


def validate_order_type(order_type: str) -> str:
    if order_type is None:
        raise ValidationError("order type is required")

    normalized = order_type.strip().upper()
    if normalized not in _ALLOWED_ORDER_TYPES:
        raise ValidationError("order type must be MARKET or LIMIT")

    return normalized


def validate_quantity(quantity: float) -> float:
    if quantity is None:
        raise ValidationError("quantity is required")

    if quantity <= 0:
        raise ValidationError("quantity must be greater than 0")

    return float(quantity)


def validate_price(price: float | None, order_type: str) -> float | None:
    normalized_order_type = validate_order_type(order_type)

    if normalized_order_type == "LIMIT":
        if price is None:
            raise ValidationError("price is required for LIMIT orders")
        if price <= 0:
            raise ValidationError("price must be greater than 0")
        return float(price)

    return None
