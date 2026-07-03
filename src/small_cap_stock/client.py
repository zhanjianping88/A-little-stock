from __future__ import annotations

import logging
import math
from concurrent.futures import ThreadPoolExecutor, as_completed
from typing import Any

import requests
from requests.adapters import HTTPAdapter

from small_cap_stock.config import SelectionSettings
from small_cap_stock.models import FinancialReport, KlineBar, QuoteSnapshot
from small_cap_stock.utils import build_secid, retry


LOGGER = logging.getLogger(__name__)


class EastMoneyClient:
    def __init__(self, settings: SelectionSettings, session: requests.Session | None = None) -> None:
        self.settings = settings
        self.session = session or requests.Session()
        self.session.headers.update(
            {
                "User-Agent": (
                    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
                    "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0 Safari/537.36"
                ),
                "Referer": "https://quote.eastmoney.com/",
            }
        )
        adapter = HTTPAdapter(pool_connections=max(self.settings.max_workers, 10), pool_maxsize=max(self.settings.max_workers * 3, 30))
        self.session.mount("https://", adapter)
        self.session.mount("http://", adapter)

    def _get_json(self, url: str, params: dict[str, Any]) -> dict[str, Any]:
        def operation() -> dict[str, Any]:
            response = self.session.get(url, params=params, timeout=self.settings.request_timeout_seconds)
            response.raise_for_status()
            payload = response.json()
            if payload.get("success") is False:
                raise ValueError(payload.get("message") or "EastMoney API returned an error.")
            return payload

        return retry(operation, attempts=self.settings.retry_attempts)

    def fetch_all_quotes(self) -> list[QuoteSnapshot]:
        page_size = 100
        base_params = {
            "pz": page_size,
            "po": 1,
            "np": 1,
            "ut": "bd1d9ddb04089700cf9c27f6f7426281",
            "fltt": 2,
            "invt": 2,
            "fid": "f12",
            "fs": "m:0+t:6,m:1+t:2",
            "fields": "f12,f14,f2,f20,f100,f13",
        }
        first_page = self._get_json(
            "https://push2delay.eastmoney.com/api/qt/clist/get",
            params={**base_params, "pn": 1},
        )
        data = first_page.get("data") or {}
        total = int(data.get("total") or 0)
        quotes = self._parse_quotes(data.get("diff") or [])
        total_pages = math.ceil(total / page_size)
        if total_pages <= 1:
            return quotes

        finance_workers = max(1, min(self.settings.max_workers, 5))
        with ThreadPoolExecutor(max_workers=finance_workers) as executor:
            future_to_page = {
                executor.submit(
                    self._get_json,
                    "https://push2delay.eastmoney.com/api/qt/clist/get",
                    {**base_params, "pn": page_number},
                ): page_number
                for page_number in range(2, total_pages + 1)
            }
            for future in as_completed(future_to_page):
                page_payload = future.result()
                quotes.extend(self._parse_quotes((page_payload.get("data") or {}).get("diff") or []))
        return quotes

    @staticmethod
    def _parse_quotes(rows: list[dict[str, Any]]) -> list[QuoteSnapshot]:
        quotes: list[QuoteSnapshot] = []
        for item in rows:
            try:
                quotes.append(
                    QuoteSnapshot(
                        code=str(item["f12"]),
                        name=str(item["f14"]),
                        price=float(item["f2"] or 0),
                        market_cap=float(item["f20"] or 0),
                        industry=str(item.get("f100") or "-"),
                        market=int(item.get("f13") or 0),
                    )
                )
            except (KeyError, TypeError, ValueError):
                continue
        return quotes

    def fetch_latest_financial_reports(self) -> dict[str, FinancialReport]:
        rows = self._fetch_financial_rows('(ISNEW="1")')
        return {row.code: row for row in rows}

    def fetch_financial_reports_by_qdate(self, qdate: str) -> dict[str, FinancialReport]:
        rows = self._fetch_financial_rows(f'(QDATE="{qdate}")')
        return {row.code: row for row in rows}

    def _fetch_financial_rows(self, filter_expr: str) -> list[FinancialReport]:
        base_params = {
            "reportName": "RPT_LICO_FN_CPD",
            "columns": "SECURITY_CODE,QDATE,REPORTDATE,PARENT_NETPROFIT",
            "filter": filter_expr,
            "sortColumns": "SECURITY_CODE",
            "sortTypes": "1",
            "pageSize": 500,
            "source": "HSF10",
            "client": "PC",
        }
        first_page = self._get_json(
            "https://datacenter.eastmoney.com/securities/api/data/v1/get",
            params={**base_params, "pageNumber": 1},
        )
        result = first_page.get("result") or {}
        pages = int(result.get("pages") or 0)
        rows = self._parse_financial_rows(result.get("data") or [])
        if pages <= 1:
            return rows

        with ThreadPoolExecutor(max_workers=self.settings.max_workers) as executor:
            future_to_page = {
                executor.submit(
                    self._get_json,
                    "https://datacenter.eastmoney.com/securities/api/data/v1/get",
                    {**base_params, "pageNumber": page_number},
                ): page_number
                for page_number in range(2, pages + 1)
            }
            for future in as_completed(future_to_page):
                page_payload = future.result()
                rows.extend(self._parse_financial_rows((page_payload.get("result") or {}).get("data") or []))
        return rows

    @staticmethod
    def _parse_financial_rows(rows: list[dict[str, Any]]) -> list[FinancialReport]:
        reports: list[FinancialReport] = []
        for row in rows:
            netprofit = row.get("PARENT_NETPROFIT")
            if netprofit in (None, ""):
                continue
            reports.append(
                FinancialReport(
                    code=str(row["SECURITY_CODE"]),
                    qdate=str(row["QDATE"]),
                    report_date=str(row["REPORTDATE"]).split(" ")[0],
                    parent_netprofit=float(netprofit),
                )
            )
        return reports

    def fetch_recent_klines(self, code: str, market: int, limit: int = 6) -> list[KlineBar]:
        payload = self._get_json(
            "https://push2his.eastmoney.com/api/qt/stock/kline/get",
            params={
                "secid": build_secid(code, market),
                "klt": 101,
                "fqt": 1,
                "lmt": limit,
                "end": "20500101",
                "fields1": "f1,f2,f3,f4,f5",
                "fields2": "f51,f52,f53,f54,f55,f56,f57,f58,f59,f60,f61",
            },
        )
        raw_klines = (payload.get("data") or {}).get("klines") or []
        bars: list[KlineBar] = []
        for row in raw_klines:
            parts = str(row).split(",")
            if len(parts) < 3:
                continue
            bars.append(KlineBar(trade_date=parts[0], close=float(parts[2])))
        return bars
