import unittest

import _bootstrap
from small_cap_stock.config import SelectionSettings
from small_cap_stock.models import QuoteSnapshot
from small_cap_stock.plugins.quote_filters import ExcludedBoardFilterPlugin, NameExclusionFilterPlugin


class QuoteFilterTests(unittest.TestCase):
    def test_excludes_non_main_board_and_special_names(self) -> None:
        quotes = [
            QuoteSnapshot(code="600001", name="正常股份", price=12.3, market_cap=1_800_000_000, industry="银行", market=1),
            QuoteSnapshot(code="300001", name="创业样本", price=10.0, market_cap=1_200_000_000, industry="电子", market=0),
            QuoteSnapshot(code="688001", name="科创样本", price=20.0, market_cap=1_300_000_000, industry="半导体", market=1),
            QuoteSnapshot(code="830001", name="北交样本", price=8.0, market_cap=900_000_000, industry="制造", market=0),
            QuoteSnapshot(code="600002", name="*ST示例", price=5.0, market_cap=1_000_000_000, industry="地产", market=1),
            QuoteSnapshot(code="600003", name="即将退市", price=6.0, market_cap=1_100_000_000, industry="零售", market=1),
        ]
        settings = SelectionSettings()

        stage_one = ExcludedBoardFilterPlugin().apply(quotes, settings)
        filtered = NameExclusionFilterPlugin().apply(stage_one, settings)

        self.assertEqual([quote.code for quote in filtered], ["600001"])


if __name__ == "__main__":
    unittest.main()
