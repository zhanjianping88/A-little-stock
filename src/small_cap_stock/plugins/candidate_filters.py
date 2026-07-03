from __future__ import annotations

from small_cap_stock.config import SelectionSettings
from small_cap_stock.models import StockCandidate
from small_cap_stock.plugins.base import Plugin


class PositiveTtmProfitFilterPlugin(Plugin[StockCandidate]):
    def apply(self, items: list[StockCandidate], settings: SelectionSettings) -> list[StockCandidate]:
        del settings
        return [item for item in items if item.net_profit_ttm is not None and item.net_profit_ttm > 0]


class MarketCapFilterPlugin(Plugin[StockCandidate]):
    def apply(self, items: list[StockCandidate], settings: SelectionSettings) -> list[StockCandidate]:
        limit = settings.market_cap_limit_billion * 100_000_000
        return [item for item in items if item.market_cap < limit]

