from __future__ import annotations

from collections.abc import Mapping

from small_cap_stock.models import FinancialReport


def required_reference_qdates(report: FinancialReport) -> set[str]:
    year = int(report.qdate[:4])
    quarter = report.qdate[-2:]
    if quarter == "Q4":
        return set()
    return {f"{year - 1}Q4", f"{year - 1}{quarter}"}


def compute_ttm_profit(
    latest_report: FinancialReport,
    reference_reports: Mapping[str, FinancialReport],
) -> float | None:
    quarter = latest_report.qdate[-2:]
    if quarter == "Q4":
        return latest_report.parent_netprofit

    required_qdates = required_reference_qdates(latest_report)
    if not required_qdates.issubset(reference_reports.keys()):
        return None

    prior_annual = reference_reports[f"{int(latest_report.qdate[:4]) - 1}Q4"]
    prior_same_quarter = reference_reports[f"{int(latest_report.qdate[:4]) - 1}{quarter}"]
    return latest_report.parent_netprofit + prior_annual.parent_netprofit - prior_same_quarter.parent_netprofit

