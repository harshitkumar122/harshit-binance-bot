#!/usr/bin/env python3
# cli.py — Binance Futures Testnet Trading Bot  (CLI entry point)
#
# Usage examples:
#   python cli.py place --symbol BTCUSDT --side BUY  --type MARKET --quantity 0.001
#   python cli.py place --symbol BTCUSDT --side SELL --type LIMIT  --quantity 0.001 --price 60000
#   python cli.py place --symbol BTCUSDT --side BUY  --type STOP_MARKET --quantity 0.001 --stop-price 58000
#   python cli.py twap  --symbol BTCUSDT --side BUY  --quantity 0.005 --parts 5 --interval 5
#   python cli.py place --symbol BTCUSDT --side BUY  --type MARKET --quantity 0.001 --simulate

from __future__ import annotations

import argparse
import json
import sys

from bot.logging_config import setup_logging, get_logger
from bot.validators import (
    validate_symbol, validate_side, validate_order_type,
    validate_quantity, validate_price, validate_stop_price,
    ValidationError,
)
from bot.orders import place_order, place_twap_order

logger = get_logger("cli")


# ── pretty-print helpers ───────────────────────────────────────────────────────

def _print_order_summary(symbol, side, order_type, quantity,
                         price=None, stop_price=None):
    print("\n" + "=" * 52)
    print("  ORDER REQUEST SUMMARY")
    print("=" * 52)
    print(f"  Symbol     : {symbol}")
    print(f"  Side       : {side}")
    print(f"  Type       : {order_type}")
    print(f"  Quantity   : {quantity}")
    if price:
        print(f"  Price      : {price}")
    if stop_price:
        print(f"  Stop Price : {stop_price}")
    print("=" * 52)


def _print_order_response(order: dict):
    print("\n  ORDER RESPONSE")
    print("-" * 52)
    fields = [
        ("Order ID",      order.get("orderId")),
        ("Status",        order.get("status")),
        ("Executed Qty",  order.get("executedQty")),
        ("Avg Price",     order.get("avgPrice")),
        ("Simulated",     order.get("_simulated", False)),
    ]
    for label, value in fields:
        if value is not None:
            print(f"  {label:<14}: {value}")
    print("-" * 52)


# ── sub-command handlers ───────────────────────────────────────────────────────

def cmd_place(args, client, simulate: bool):
    """Handle the 'place' sub-command."""
    try:
        symbol     = validate_symbol(args.symbol)
        side       = validate_side(args.side)
        order_type = validate_order_type(args.type)
        quantity   = validate_quantity(args.quantity)
        price      = validate_price(args.price, order_type)
        stop_price = validate_stop_price(args.stop_price, order_type)
    except ValidationError as exc:
        logger.error("Validation failed: %s", exc)
        print(f"\n[ERROR] {exc}")
        sys.exit(1)

    _print_order_summary(symbol, side, order_type, quantity, price, stop_price)

    try:
        order = place_order(
            client, symbol, side, order_type,
            quantity, price, stop_price, simulation=simulate,
        )
    except Exception as exc:
        print(f"\n[FAILED] Order could not be placed: {exc}")
        logger.error("place_order raised: %s", exc)
        sys.exit(1)

    _print_order_response(order)
    print("\n  ✅  Order placed successfully!\n")


def cmd_twap(args, client, simulate: bool):
    """Handle the 'twap' sub-command."""
    try:
        symbol   = validate_symbol(args.symbol)
        side     = validate_side(args.side)
        quantity = validate_quantity(args.quantity)
        parts    = int(args.parts)
        interval = int(args.interval)
        if parts < 1:
            raise ValidationError("--parts must be >= 1.")
        if interval < 0:
            raise ValidationError("--interval must be >= 0.")
    except ValidationError as exc:
        logger.error("Validation failed: %s", exc)
        print(f"\n[ERROR] {exc}")
        sys.exit(1)

    print("\n" + "=" * 52)
    print("  TWAP ORDER SUMMARY")
    print("=" * 52)
    print(f"  Symbol     : {symbol}")
    print(f"  Side       : {side}")
    print(f"  Total Qty  : {quantity}")
    print(f"  Parts      : {parts}")
    print(f"  Interval   : {interval}s")
    print("=" * 52)

    try:
        orders = place_twap_order(
            client, symbol, side, quantity,
            num_parts=parts, interval_seconds=interval, simulation=simulate,
        )
    except Exception as exc:
        print(f"\n[FAILED] TWAP could not be executed: {exc}")
        sys.exit(1)

    print(f"\n  TWAP RESULTS — {len(orders)} slices\n" + "-" * 52)
    for o in orders:
        print(f"  Part {o.get('_twap_part', '?')} | "
              f"ID={o.get('orderId')} | "
              f"Status={o.get('status')} | "
              f"Qty={o.get('executedQty', o.get('origQty'))}")
    print("-" * 52)
    print("\n  ✅  TWAP order complete!\n")


# ── argument parser ────────────────────────────────────────────────────────────

def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="trading_bot",
        description="Binance Futures Testnet Trading Bot — by Harshit",
    )
    parser.add_argument(
        "--simulate", action="store_true",
        help="Run in simulation mode (no real API calls).",
    )
    parser.add_argument(
        "--log-level", default="INFO",
        choices=["DEBUG", "INFO", "WARNING", "ERROR"],
        help="Logging verbosity (default: INFO).",
    )

    sub = parser.add_subparsers(dest="command", required=True)

    # ── place ──────────────────────────────────────────────────────────────────
    p_place = sub.add_parser("place", help="Place a single order.")
    p_place.add_argument("--symbol",     required=True, help="Trading pair, e.g. BTCUSDT")
    p_place.add_argument("--side",       required=True, help="BUY or SELL")
    p_place.add_argument("--type",       required=True, dest="type",
                         help="MARKET | LIMIT | STOP_MARKET")
    p_place.add_argument("--quantity",   required=True, type=float, help="Order quantity")
    p_place.add_argument("--price",      type=float, default=None,
                         help="Limit price (required for LIMIT orders)")
    p_place.add_argument("--stop-price", type=float, default=None, dest="stop_price",
                         help="Stop price (required for STOP_MARKET orders)")

    # ── twap ───────────────────────────────────────────────────────────────────
    p_twap = sub.add_parser("twap", help="Execute a TWAP order.")
    p_twap.add_argument("--symbol",   required=True, help="Trading pair, e.g. BTCUSDT")
    p_twap.add_argument("--side",     required=True, help="BUY or SELL")
    p_twap.add_argument("--quantity", required=True, type=float, help="Total quantity")
    p_twap.add_argument("--parts",    type=int, default=5,  help="Number of slices (default 5)")
    p_twap.add_argument("--interval", type=int, default=5,  help="Seconds between slices (default 5)")

    return parser


# ── main ───────────────────────────────────────────────────────────────────────

def main():
    parser = build_parser()
    args   = parser.parse_args()

    setup_logging(args.log_level)
    logger.info("Bot started | command=%s simulate=%s", args.command, args.simulate)

    # Build client (skip for simulation)
    client = None
    if not args.simulate:
        from config import API_KEY, API_SECRET, BASE_URL
        if API_KEY == "your_testnet_api_key_here":
            print("\n[ERROR] Please set your API keys in config.py "
                  "or via BINANCE_API_KEY / BINANCE_API_SECRET env vars.\n"
                  "       Or run with --simulate flag for a dry run.\n")
            sys.exit(1)
        from bot.client import BinanceClient
        client = BinanceClient(API_KEY, API_SECRET, BASE_URL)

    if args.command == "place":
        cmd_place(args, client, args.simulate)
    elif args.command == "twap":
        cmd_twap(args, client, args.simulate)


if __name__ == "__main__":
    main()
