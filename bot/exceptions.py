class TradingBotError(Exception):
    """Base exception for trading bot errors."""


class ValidationError(TradingBotError):
    """Raised when user input is invalid."""


class APIError(TradingBotError):
    """Raised when Binance API returns an error."""

    def __init__(self, message: str, status_code: int | None = None, code: int | None = None):
        super().__init__(message)
        self.status_code = status_code
        self.code = code


class NetworkError(TradingBotError):
    """Raised when a network-level failure occurs."""
