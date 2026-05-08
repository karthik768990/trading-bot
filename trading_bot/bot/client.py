import hashlib
import hmac
import time
from urllib.parse import urlencode

import requests

from bot.logging_config import get_logger

logger = get_logger("client")

BASE_URL = "https://testnet.binancefuture.com"


class BinanceAPIError(Exception):
    def __init__(self, code: int, message: str):
        self.code = code
        self.message = message
        super().__init__(f"Binance API Error {code}: {message}")


class BinanceClient:
    def __init__(self, api_key: str, api_secret: str, base_url: str = BASE_URL):
        self.api_key = api_key
        self.api_secret = api_secret
        self.base_url = base_url.rstrip("/")
        self.session = requests.Session()
        self.session.headers.update(
            {
                "X-MBX-APIKEY": self.api_key,
                "Content-Type": "application/x-www-form-urlencoded",
            }
        )
        logger.info(f"BinanceClient initialized. Base URL: {self.base_url}")

    def _sign(self, params: dict) -> dict:
        params["timestamp"] = int(time.time() * 1000)
        query_string = urlencode(params)
        signature = hmac.new(
            self.api_secret.encode("utf-8"),
            query_string.encode("utf-8"),
            hashlib.sha256,
        ).hexdigest()
        params["signature"] = signature
        return params

    def _request(self, method: str, endpoint: str, params: dict = None, signed: bool = False):
        url = f"{self.base_url}{endpoint}"
        params = params or {}

        if signed:
            params = self._sign(params)

        logger.debug(f"Request: {method.upper()} {url} | params={self._sanitize(params)}")

        try:
            response = self.session.request(method, url, params=params if method == "GET" else None, data=params if method == "POST" else None)
        except requests.exceptions.ConnectionError as e:
            logger.error(f"Network connection error: {e}")
            raise ConnectionError(f"Failed to connect to Binance API: {e}") from e
        except requests.exceptions.Timeout as e:
            logger.error(f"Request timed out: {e}")
            raise TimeoutError(f"Binance API request timed out: {e}") from e
        except requests.exceptions.RequestException as e:
            logger.error(f"Unexpected request error: {e}")
            raise RuntimeError(f"Unexpected error during API request: {e}") from e

        logger.debug(f"Response: HTTP {response.status_code} | body={response.text[:500]}")

        try:
            data = response.json()
        except ValueError:
            logger.error(f"Non-JSON response received: {response.text}")
            raise RuntimeError(f"Non-JSON response from Binance: {response.text}")

        if isinstance(data, dict) and "code" in data and data["code"] != 200:
            logger.error(f"API error {data['code']}: {data.get('msg', 'No message')}")
            raise BinanceAPIError(data["code"], data.get("msg", "Unknown API error"))

        return data

    def _sanitize(self, params: dict) -> dict:
        safe = params.copy()
        if "signature" in safe:
            safe["signature"] = "***"
        return safe

    def get_server_time(self) -> dict:
        return self._request("GET", "/fapi/v1/time")

    def get_account_info(self) -> dict:
        return self._request("GET", "/fapi/v2/account", signed=True)

    def get_exchange_info(self) -> dict:
        return self._request("GET", "/fapi/v1/exchangeInfo")

    def place_order(self, **kwargs) -> dict:
        return self._request("POST", "/fapi/v1/order", params=kwargs, signed=True)
