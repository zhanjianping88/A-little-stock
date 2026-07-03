import unittest

import _bootstrap
from small_cap_stock.config import SelectionSettings
from small_cap_stock.models import FinancialReport, KlineBar, QuoteSnapshot
from small_cap_stock.pipeline import SelectionRunner


class FakeEastMoneyClient:
    def fetch_all_quotes(self):
        return [
            QuoteSnapshot(code="600455", name="博通股份", price=22.97, market_cap=1_841_000_000, industry="教育", market=1),
            QuoteSnapshot(code="002316", name="亚联发展", price=4.16, market_cap=1_639_310_400, industry="通信服务", market=0),
            QuoteSnapshot(code="300001", name="创业样本", price=10.0, market_cap=1_000_000_000, industry="电子", market=0),
        ]

    def fetch_latest_financial_reports(self):
        return {
            "600455": FinancialReport(code="600455", qdate="2025Q4", report_date="2025-12-31", parent_netprofit=32_000_000),
            "002316": FinancialReport(code="002316", qdate="2026Q1", report_date="2026-03-31", parent_netprofit=1_428_355.61),
        }

    def fetch_financial_reports_by_qdate(self, qdate: str):
        if qdate == "2025Q4":
            return {"002316": FinancialReport(code="002316", qdate="2025Q4", report_date="2025-12-31", parent_netprofit=6_166_423.30)}
        if qdate == "2025Q1":
            return {"002316": FinancialReport(code="002316", qdate="2025Q1", report_date="2025-03-31", parent_netprofit=3_415_360.16)}
        return {}

    def fetch_recent_klines(self, code: str, market: int, limit: int = 6):
        bars = {
            "600455": [
                KlineBar(trade_date="2026-06-26", close=21.16),
                KlineBar(trade_date="2026-06-29", close=21.55),
                KlineBar(trade_date="2026-06-30", close=21.90),
                KlineBar(trade_date="2026-07-01", close=22.14),
                KlineBar(trade_date="2026-07-02", close=22.48),
                KlineBar(trade_date="2026-07-03", close=22.97),
            ],
            "002316": [
                KlineBar(trade_date="2026-06-26", close=4.06),
                KlineBar(trade_date="2026-06-29", close=4.03),
                KlineBar(trade_date="2026-06-30", close=4.06),
                KlineBar(trade_date="2026-07-01", close=4.19),
                KlineBar(trade_date="2026-07-02", close=4.17),
                KlineBar(trade_date="2026-07-03", close=4.16),
            ],
        }
        return bars[code][-limit:]


class PipelineTests(unittest.TestCase):
    def test_runner_filters_sorts_and_reranks_results(self) -> None:
        runner = SelectionRunner(client=FakeEastMoneyClient(), settings=SelectionSettings(market_cap_limit_billion=20))

        result = runner.run()

        self.assertEqual(result.total_selected, 2)
        self.assertEqual([item.code for item in result.stocks], ["002316", "600455"])
        self.assertEqual([item.rank for item in result.stocks], [1, 2])
        self.assertAlmostEqual(result.stocks[0].net_profit_ttm_billion, 0.04, places=2)
        self.assertAlmostEqual(result.stocks[1].five_day_change_pct, 8.55, places=2)


if __name__ == "__main__":
    unittest.main()
