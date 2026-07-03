from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime


@dataclass(slots=True)
class QuoteSnapshot:
    code: str
    name: str
    price: float
    market_cap: float
    industry: str
    market: int


@dataclass(slots=True)
class FinancialReport:
    code: str
    qdate: str
    report_date: str
    parent_netprofit: float


@dataclass(slots=True)
class KlineBar:
    trade_date: str
    close: float


@dataclass(slots=True)
class StockCandidate:
    code: str
    name: str
    price: float
    market_cap: float
    industry: str
    market: int
    latest_report: FinancialReport
    net_profit_ttm: float | None = None


@dataclass(slots=True)
class SelectedStock:
    rank: int
    code: str
    name: str
    price: float
    market_cap_billion: float
    net_profit_ttm_billion: float
    five_day_change_pct: float
    industry: str


@dataclass(slots=True)
class SelectionResult:
    stocks: list[SelectedStock]
    total_selected: int
    generated_at: datetime = field(default_factory=datetime.now)

