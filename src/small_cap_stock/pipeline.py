from __future__ import annotations

import logging
from concurrent.futures import ThreadPoolExecutor, as_completed

from small_cap_stock.client import EastMoneyClient
from small_cap_stock.config import SelectionSettings
from small_cap_stock.finance import compute_ttm_profit, required_reference_qdates
from small_cap_stock.market_data import calculate_five_day_change
from small_cap_stock.models import FinancialReport, QuoteSnapshot, SelectedStock, SelectionResult, StockCandidate
from small_cap_stock.plugins.candidate_filters import MarketCapFilterPlugin, PositiveTtmProfitFilterPlugin
from small_cap_stock.plugins.quote_filters import ExcludedBoardFilterPlugin, NameExclusionFilterPlugin, TradableQuoteFilterPlugin
from small_cap_stock.plugins.result_plugins import SortByMarketCapPlugin


LOGGER = logging.getLogger(__name__)


class SelectionRunner:
    def __init__(
        self,
        client: EastMoneyClient,
        settings: SelectionSettings | None = None,
        quote_plugins=None,
        candidate_plugins=None,
        result_plugins=None,
    ) -> None:
        self.client = client
        self.settings = settings or SelectionSettings()
        self.quote_plugins = quote_plugins or [
            ExcludedBoardFilterPlugin(),
            NameExclusionFilterPlugin(),
            TradableQuoteFilterPlugin(),
        ]
        self.candidate_plugins = candidate_plugins or [
            PositiveTtmProfitFilterPlugin(),
            MarketCapFilterPlugin(),
        ]
        self.result_plugins = result_plugins or [SortByMarketCapPlugin()]

    def run(self) -> SelectionResult:
        LOGGER.info("开始下载股票……")
        quotes = self.client.fetch_all_quotes()
        LOGGER.info("共%s只股票", len(quotes))
        filtered_quotes = self._apply_quote_plugins(quotes)

        LOGGER.info("开始下载财务……")
        latest_reports = self.client.fetch_latest_financial_reports()
        candidates = self._build_candidates(filtered_quotes, latest_reports)

        required_qdates = self._collect_required_qdates(candidates)
        reference_reports = self._fetch_reference_reports(required_qdates)
        enriched_candidates = self._attach_ttm_profit(candidates, reference_reports)
        filtered_candidates = self._apply_candidate_plugins(enriched_candidates)

        LOGGER.info("开始计算涨跌幅……")
        results = self._build_results(filtered_candidates)
        ranked_results = self._apply_result_plugins(results)

        LOGGER.info("过滤后：%s只股票", len(ranked_results))
        return SelectionResult(stocks=ranked_results, total_selected=len(ranked_results))

    def _apply_quote_plugins(self, quotes: list[QuoteSnapshot]) -> list[QuoteSnapshot]:
        current = quotes
        for plugin in self.quote_plugins:
            current = plugin.apply(current, self.settings)
        return current

    def _build_candidates(
        self,
        quotes: list[QuoteSnapshot],
        latest_reports: dict[str, FinancialReport],
    ) -> list[StockCandidate]:
        candidates: list[StockCandidate] = []
        for quote in quotes:
            latest_report = latest_reports.get(quote.code)
            if latest_report is None:
                continue
            candidates.append(
                StockCandidate(
                    code=quote.code,
                    name=quote.name,
                    price=quote.price,
                    market_cap=quote.market_cap,
                    industry=quote.industry,
                    market=quote.market,
                    latest_report=latest_report,
                )
            )
        return candidates

    @staticmethod
    def _collect_required_qdates(candidates: list[StockCandidate]) -> set[str]:
        required: set[str] = set()
        for candidate in candidates:
            required.update(required_reference_qdates(candidate.latest_report))
        return required

    def _fetch_reference_reports(self, required_qdates: set[str]) -> dict[str, dict[str, FinancialReport]]:
        reports_by_qdate: dict[str, dict[str, FinancialReport]] = {}
        if not required_qdates:
            return reports_by_qdate

        finance_workers = max(1, min(self.settings.max_workers, 5))
        with ThreadPoolExecutor(max_workers=finance_workers) as executor:
            future_to_qdate = {
                executor.submit(self.client.fetch_financial_reports_by_qdate, qdate): qdate
                for qdate in sorted(required_qdates)
            }
            for future in as_completed(future_to_qdate):
                qdate = future_to_qdate[future]
                reports_by_qdate[qdate] = future.result()
        return reports_by_qdate

    def _attach_ttm_profit(
        self,
        candidates: list[StockCandidate],
        reference_reports: dict[str, dict[str, FinancialReport]],
    ) -> list[StockCandidate]:
        enriched: list[StockCandidate] = []
        for candidate in candidates:
            reference_map = {
                qdate: reports[candidate.code]
                for qdate, reports in reference_reports.items()
                if candidate.code in reports
            }
            candidate.net_profit_ttm = compute_ttm_profit(candidate.latest_report, reference_map)
            if candidate.net_profit_ttm is None:
                continue
            enriched.append(candidate)
        return enriched

    def _apply_candidate_plugins(self, candidates: list[StockCandidate]) -> list[StockCandidate]:
        current = candidates
        for plugin in self.candidate_plugins:
            current = plugin.apply(current, self.settings)
        return current

    def _build_results(self, candidates: list[StockCandidate]) -> list[SelectedStock]:
        stocks: list[SelectedStock] = []
        with ThreadPoolExecutor(max_workers=self.settings.max_workers) as executor:
            future_to_candidate = {
                executor.submit(self.client.fetch_recent_klines, candidate.code, candidate.market, 6): candidate
                for candidate in candidates
            }
            for future in as_completed(future_to_candidate):
                candidate = future_to_candidate[future]
                try:
                    klines = future.result()
                    five_day_change = round(calculate_five_day_change(klines), 2)
                except Exception as exc:  # noqa: BLE001
                    LOGGER.warning("Skipping %s because kline data is unavailable: %s", candidate.code, exc)
                    continue

                stocks.append(
                    SelectedStock(
                        rank=0,
                        code=candidate.code,
                        name=candidate.name,
                        price=round(candidate.price, 2),
                        market_cap_billion=round(candidate.market_cap / 100_000_000, 2),
                        net_profit_ttm_billion=round((candidate.net_profit_ttm or 0) / 100_000_000, 2),
                        five_day_change_pct=five_day_change,
                        industry=candidate.industry,
                    )
                )
        return stocks

    def _apply_result_plugins(self, results: list[SelectedStock]) -> list[SelectedStock]:
        current = results
        for plugin in self.result_plugins:
            current = plugin.apply(current, self.settings)
        return current
