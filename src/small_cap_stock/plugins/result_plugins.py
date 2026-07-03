from __future__ import annotations

from small_cap_stock.config import SelectionSettings
from small_cap_stock.models import SelectedStock
from small_cap_stock.plugins.base import Plugin


class SortByMarketCapPlugin(Plugin[SelectedStock]):
    def apply(self, items: list[SelectedStock], settings: SelectionSettings) -> list[SelectedStock]:
        del settings
        ranked = sorted(items, key=lambda item: item.market_cap_billion)
        for index, item in enumerate(ranked, start=1):
            item.rank = index
        return ranked

