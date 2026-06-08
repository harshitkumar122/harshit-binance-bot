# bot/client.py — Low-level Binance Futures Testnet REST client

from __future__ import annotations

import hashlib
import hmac
import time
import urllib.parse
from typing import Any, Dict, Optional

import requests

from bot.logging_config import get_logger

logger = get_logger("client")

BASE_URL = "https://testnet.binancefuture.com"
TIMEOUT  = 10   # seconds


class BinanceClientError(Exception):
    """Raised for Binance API or network errors."""


class BinanceClient:
    """
    Thin wrapper around Binance Futures Testnet REST API.
    Handles request signing, error parsing, and logging.
    """

    def __init__(self, api_key: str, api_secret: str, base_url: str = BASE_URL):
        self.api_key    = api_key
        self.api_secret = api_secret
        self.base_url   = base_url.rstrip("/")
        self.session    = requests.Session()
        self.session.headers.update({
            "X-MBX-APIKEY": self.api_key,
            "Content-Type": "application/x-www-form-urlencoded",
        })
        logger.info("BinanceClient initialised — base_url=%s", self.base_url)

    # ── internal helpers ──────────────────────────────────────────────────────

    def _sign(self, params: Dict[str, Any]) -> Dict[str, Any]:
        params["timestamp"] = int(time.time() * 1000)
        query = urllib.parse.urlencode(params)
        signature = hmac.new(
            self.api_secret.encode("utf-8"),
            query.encode("utf-8"),
            hashlib.sha256,
        ).hexdigest()
        params["signature"] = signature
        return params

    def _request(self, method: str, path: str,
                 params: Optional[Dict] = None, signed: bool = True) -> Any:
        params = params or {}
        if signed:
            params = self._sign(params)

        url = f"{self.base_url}{path}"
        logger.debug("REQUEST  %s %s  params=%s", method.upper(), path,
                     {k: v for k, v in params.items() if k != "signature"})

        try:
            resp = self.session.request(
                method, url,
                params=params if method.upper() == "GET" else None,
                data=params  if method.upper() != "GET" else None,
                timeout=TIMEOUT,
            )
        except requests.exceptions.ConnectionError as exc:
            logger.error("Network error: %s", exc)
            raise BinanceClientError(f"Network error: {exc}") from exc
        except requests.exceptions.Timeout:
            logger.error("Request timed out (%ss)", TIMEOUT)
            raise BinanceClientError("Request timed out.")

        logger.debug("RESPONSE %s %s", resp.status_code, resp.text[:500])

        if not resp.ok:
            try:
                err = resp.json()
                msg = f"[{err.get('code')}] {err.get('msg', resp.text)}"
            except Exception:
                msg = resp.text
            logger.error("API error: %s", msg)
            raise BinanceClientError(f"API error: {msg}")

        return resp.json()

    # ── public methods ────────────────────────────────────────────────────────

    def get_server_time(self) -> int:
        data = self._request("GET", "/fapi/v1/time", signed=False)
        return data["serverTime"]

    def new_order(self, **kwargs) -> Dict[str, Any]:
        """Place a new futures order. Pass Binance API params as kwargs."""
        return self._request("POST", "/fapi/v1/order", params=kwargs)
