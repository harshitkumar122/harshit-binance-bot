# bot/orders.py — Order placement logic (market, limit, stop-market, twap)

from __future__ import annotations

import time
import random
from typing import Any, Dict, List, Optional

from bot.client import BinanceClient, BinanceClientError
from bot.logging_config import get_logger

logger = get_logger("orders")


# ── helpers ────────────────────────────────────────────────────────────────────

def _sim_order(symbol: str, side: str, order_type: str,
               quantity: float, price: Optional[float] = None,
               stop_price: Optional[float] = None) -> Dict[str, Any]:
    """Return a simulated order dict (no network call)."""
    order: Dict[str, Any] = {
        "orderId":     random.randint(10_000_000, 99_999_999),
        "symbol":      symbol,
        "side":        side,
        "type":        order_type,
        "origQty":     str(quantity),
        "executedQty": str(quantity) if order_type == "MARKET" else "0",
        "status":      "FILLED"     if order_type == "MARKET" else "NEW",
        "avgPrice":    str(price or 0),
        "updateTime":  int(time.time() * 1000),
        "_simulated":  True,
    }
    if price:
        order["price"] = str(price)
    if stop_price:
        order["stopPrice"] = str(stop_price)
    return order


# ── order functions ────────────────────────────────────────────────────────────

def place_order(
    client:      Optional[BinanceClient],
    symbol:      str,
    side:        str,
    order_type:  str,
    quantity:    float,
    price:       Optional[float] = None,
    stop_price:  Optional[float] = None,
    simulation:  bool = False,
) -> Dict[str, Any]:
    """
    Place a single order — market, limit, or stop-market.
    Returns the raw order dict from the exchange (or simulation).
    """
    logger.info(
        "Placing %s %s order | symbol=%s qty=%s price=%s stop=%s simulation=%s",
        side, order_type, symbol, quantity, price, stop_price, simulation,
    )

    if simulation:
        order = _sim_order(symbol, side, order_type, quantity, price, stop_price)
        logger.info("Simulated order created | orderId=%s status=%s",
                    order["orderId"], order["status"])
        return order

    # Build params for real API call
    params: Dict[str, Any] = dict(
        symbol   = symbol,
        side     = side,
        type     = order_type,
        quantity = quantity,
    )
    if order_type == "LIMIT":
        params["price"]       = price
        params["timeInForce"] = "GTC"
    if order_type == "STOP_MARKET":
        params["stopPrice"] = stop_price

    try:
        order = client.new_order(**params)  # type: ignore[union-attr]
        logger.info("Order accepted | orderId=%s status=%s executedQty=%s",
                    order.get("orderId"), order.get("status"), order.get("executedQty"))
        return order
    except BinanceClientError as exc:
        logger.error("Order failed: %s", exc)
        raise


def place_twap_order(
    client:           Optional[BinanceClient],
    symbol:           str,
    side:             str,
    total_quantity:   float,
    num_parts:        int   = 5,
    interval_seconds: int   = 5,
    simulation:       bool  = False,
) -> List[Dict[str, Any]]:
    """
    TWAP — splits total_quantity into num_parts equal market orders
    spaced interval_seconds apart.
    """
    part_qty = round(total_quantity / num_parts, 6)
    logger.info(
        "TWAP started | symbol=%s side=%s total=%s parts=%s interval=%ss",
        symbol, side, total_quantity, num_parts, interval_seconds,
    )

    orders: List[Dict[str, Any]] = []
    for i in range(1, num_parts + 1):
        logger.info("TWAP slice %d/%d — placing MARKET %s %s %s",
                    i, num_parts, side, part_qty, symbol)
        order = place_order(client, symbol, side, "MARKET",
                            part_qty, simulation=simulation)
        order["_twap_part"] = f"{i}/{num_parts}"
        orders.append(order)
        if i < num_parts:
            logger.info("Waiting %ds before next slice…", interval_seconds)
            time.sleep(interval_seconds)

    logger.info("TWAP complete — %d slices executed", len(orders))
    return orders
