from __future__ import annotations

from small_cap_stock.config import SelectionSettings
from small_cap_stock.models import QuoteSnapshot
from small_cap_stock.plugins.base import Plugin
from small_cap_stock.utils import is_main_board_code


class ExcludedBoardFilterPlugin(Plugin[QuoteSnapshot]):
    def apply(self, items: list[QuoteSnapshot], settings: SelectionSettings) -> list[QuoteSnapshot]:
        del settings
        return [item for item in items if is_main_board_code(item.code)]


class NameExclusionFilterPlugin(Plugin[QuoteSnapshot]):
    def apply(self, items: list[QuoteSnapshot], settings: SelectionSettings) -> list[QuoteSnapshot]:
        del settings
        excluded_prefixes = ("ST", "*ST", "SST", "S*ST")
        filtered: list[QuoteSnapshot] = []
        for item in items:
            normalized = item.name.upper()
            if normalized.startswith(excluded_prefixes):
                continue
            if "退" in item.name:
                continue
            filtered.append(item)
        return filtered


class TradableQuoteFilterPlugin(Plugin[QuoteSnapshot]):
    def apply(self, items: list[QuoteSnapshot], settings: SelectionSettings) -> list[QuoteSnapshot]:
        del settings
        return [item for item in items if item.price > 0 and item.market_cap > 0]

