import unittest

import _bootstrap
from small_cap_stock.finance import compute_ttm_profit
from small_cap_stock.models import FinancialReport


class FinanceTests(unittest.TestCase):
    def test_annual_report_uses_current_profit_as_ttm(self) -> None:
        report = FinancialReport(code="600001", qdate="2025Q4", report_date="2025-12-31", parent_netprofit=125_000_000)

        ttm_profit = compute_ttm_profit(report, reference_reports={})

        self.assertEqual(ttm_profit, 125_000_000)

    def test_quarterly_report_uses_annual_minus_prior_same_quarter_plus_current(self) -> None:
        latest = FinancialReport(code="002316", qdate="2026Q1", report_date="2026-03-31", parent_netprofit=1_428_355.61)
        prior_annual = FinancialReport(code="002316", qdate="2025Q4", report_date="2025-12-31", parent_netprofit=6_166_423.30)
        prior_same_quarter = FinancialReport(code="002316", qdate="2025Q1", report_date="2025-03-31", parent_netprofit=3_415_360.16)

        ttm_profit = compute_ttm_profit(
            latest,
            reference_reports={
                "2025Q4": prior_annual,
                "2025Q1": prior_same_quarter,
            },
        )

        self.assertAlmostEqual(ttm_profit, 4_179_418.75, places=2)

    def test_quarterly_report_without_reference_returns_none(self) -> None:
        latest = FinancialReport(code="002316", qdate="2026Q1", report_date="2026-03-31", parent_netprofit=1_428_355.61)

        self.assertIsNone(compute_ttm_profit(latest, reference_reports={}))


if __name__ == "__main__":
    unittest.main()
