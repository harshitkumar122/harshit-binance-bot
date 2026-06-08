# bot/validators.py — CLI input validation

from __future__ import annotations
import re
from typing import Optional

VALID_SIDES       = {"BUY", "SELL"}
VALID_ORDER_TYPES = {"MARKET", "LIMIT", "STOP_MARKET"}


class ValidationError(ValueError):
    """Raised when user-supplied input fails validation."""


def validate_symbol(symbol: str) -> str:
    s = symbol.strip().upper()
    if not re.match(r"^[A-Z]{2,20}$", s):
        raise ValidationError(f"Invalid symbol '{symbol}'. Use letters only, e.g. BTCUSDT.")
    return s


def validate_side(side: str) -> str:
    s = side.strip().upper()
    if s not in VALID_SIDES:
        raise ValidationError(f"Invalid side '{side}'. Choose BUY or SELL.")
    return s


def validate_order_type(order_type: str) -> str:
    t = order_type.strip().upper()
    if t not in VALID_ORDER_TYPES:
        raise ValidationError(
            f"Invalid order type '{order_type}'. Choose: {', '.join(sorted(VALID_ORDER_TYPES))}."
        )
    return t


def validate_quantity(quantity) -> float:
    try:
        qty = float(quantity)
    except (TypeError, ValueError):
        raise ValidationError(f"Invalid quantity '{quantity}'. Must be a positive number.")
    if qty <= 0:
        raise ValidationError(f"Quantity must be > 0, got {qty}.")
    return qty


def validate_price(price, order_type: str) -> Optional[float]:
    if order_type.upper() == "MARKET":
        return None
    if price is None or str(price).strip() == "":
        raise ValidationError(f"--price is required for {order_type} orders.")
    try:
        p = float(price)
    except (TypeError, ValueError):
        raise ValidationError(f"Invalid price '{price}'. Must be a positive number.")
    if p <= 0:
        raise ValidationError(f"Price must be > 0, got {p}.")
    return p


def validate_stop_price(stop_price, order_type: str) -> Optional[float]:
    if order_type.upper() != "STOP_MARKET":
        return None
    if stop_price is None or str(stop_price).strip() == "":
        raise ValidationError("--stop-price is required for STOP_MARKET orders.")
    try:
        sp = float(stop_price)
    except (TypeError, ValueError):
        raise ValidationError(f"Invalid stop price '{stop_price}'.")
    if sp <= 0:
        raise ValidationError(f"Stop price must be > 0, got {sp}.")
    return sp
