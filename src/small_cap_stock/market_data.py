from __future__ import annotations

from small_cap_stock.models import KlineBar


def calculate_five_day_change(klines: list[KlineBar]) -> float:
    if len(klines) < 6:
        raise ValueError("At least 6 trading-day bars are required.")

    start_close = klines[0].close
    latest_close = klines[-1].close
    if start_close <= 0:
        raise ValueError("The starting close price must be positive.")
    return (latest_close / start_close - 1) * 100

