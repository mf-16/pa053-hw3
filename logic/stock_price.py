import os
import re
import tempfile

import yfinance as yf

os.environ.setdefault(
    "YFINANCE_CACHE_DIR",
    os.path.join(tempfile.gettempdir(), "yfinance_cache"),
)

_TICKER_RE = re.compile(r"^[A-Za-z]{1,4}$")


def get_stock_price(symbol: str) -> float:
    ticker = symbol.strip().upper()
    if not _TICKER_RE.match(ticker):
        raise ValueError("invalid stock symbol")

    info = yf.Ticker(ticker)
    for source in (
        lambda: getattr(info, "fast_info", {}).get("last_price"),
        lambda: info.info.get("regularMarketPrice"),
        lambda: info.info.get("currentPrice"),
    ):
        try:
            price = source()
        except Exception:
            price = None
        if price is not None:
            return float(price)

    history = info.history(period="5d")
    if history.empty:
        raise LookupError("stock price not found")
    return float(history["Close"].iloc[-1])
