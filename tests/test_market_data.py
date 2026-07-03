import unittest

import _bootstrap
from small_cap_stock.market_data import calculate_five_day_change
from small_cap_stock.models import KlineBar


class MarketDataTests(unittest.TestCase):
    def test_calculates_five_trading_day_change_from_six_bars(self) -> None:
        klines = [
            KlineBar(trade_date="2026-06-26", close=4.06),
            KlineBar(trade_date="2026-06-29", close=4.03),
            KlineBar(trade_date="2026-06-30", close=4.06),
            KlineBar(trade_date="2026-07-01", close=4.19),
            KlineBar(trade_date="2026-07-02", close=4.17),
            KlineBar(trade_date="2026-07-03", close=4.16),
        ]

        change = calculate_five_day_change(klines)

        self.assertAlmostEqual(change, 2.46, places=2)

    def test_raises_when_kline_count_is_insufficient(self) -> None:
        with self.assertRaises(ValueError):
            calculate_five_day_change([KlineBar(trade_date="2026-07-03", close=4.16)])


if __name__ == "__main__":
    unittest.main()
