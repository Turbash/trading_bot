from __future__ import annotations

import hashlib
import hmac
import logging
import time
from typing import Any
from urllib.parse import urlencode

import requests

from bot.exceptions import APIError, NetworkError

logger = logging.getLogger(__name__)


class BinanceFuturesClient:
    """Minimal signed REST client for Binance USDT-M Futures."""

    def __init__(
        self,
        api_key: str,
        api_secret: str,
        base_url: str = "https://testnet.binancefuture.com",
        timeout: float = 10.0,
    ) -> None:
        self.api_key = api_key
        self.api_secret = api_secret.encode("utf-8")
        self.base_url = base_url.rstrip("/")
        self.timeout = timeout
        self.session = requests.Session()
        self.session.headers.update({"X-MBX-APIKEY": self.api_key})

    def _sign_params(self, params: dict[str, Any]) -> str:
        query_string = urlencode(params, doseq=True)
        signature = hmac.new(self.api_secret, query_string.encode("utf-8"), hashlib.sha256).hexdigest()
        return f"{query_string}&signature={signature}"

    def _send_signed_request(self, method: str, path: str, params: dict[str, Any]) -> dict[str, Any]:
        params = dict(params)
        params["timestamp"] = int(time.time() * 1000)

        signed_query = self._sign_params(params)
        url = f"{self.base_url}{path}?{signed_query}"

        safe_log_params = {k: v for k, v in params.items() if k not in {"signature"}}
        logger.info("api_request method=%s path=%s params=%s", method, path, safe_log_params)

        try:
            response = self.session.request(method=method, url=url, timeout=self.timeout)
        except requests.RequestException as exc:
            logger.exception("network_error method=%s path=%s", method, path)
            raise NetworkError(f"Network failure while calling Binance API: {exc}") from exc

        logger.info(
            "api_response method=%s path=%s status_code=%s body=%s",
            method,
            path,
            response.status_code,
            response.text,
        )

        try:
            payload = response.json()
        except ValueError:
            payload = {"message": response.text}

        if response.status_code >= 400:
            message = payload.get("msg") or payload.get("message") or "Unknown Binance API error"
            code = payload.get("code") if isinstance(payload, dict) else None
            raise APIError(message=message, status_code=response.status_code, code=code)

        if not isinstance(payload, dict):
            raise APIError(message="Unexpected Binance API response format", status_code=response.status_code)

        return payload

    def place_order(
        self,
        symbol: str,
        side: str,
        order_type: str,
        quantity: float,
        price: float | None = None,
        recv_window: int = 5000,
    ) -> dict[str, Any]:
        params: dict[str, Any] = {
            "symbol": symbol,
            "side": side,
            "type": order_type,
            "quantity": quantity,
            "recvWindow": recv_window,
        }

        if order_type == "LIMIT":
            params["price"] = price
            params["timeInForce"] = "GTC"

        return self._send_signed_request("POST", "/fapi/v1/order", params)
