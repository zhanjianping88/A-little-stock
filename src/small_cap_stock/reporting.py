from __future__ import annotations

from datetime import date
from io import BytesIO
from pathlib import Path
from typing import Any

from small_cap_stock.config import SelectionSettings
from small_cap_stock.models import SelectionResult
from small_cap_stock.utils import ensure_directory


def result_to_records(result: SelectionResult) -> list[dict[str, Any]]:
    return [
        {
            "排名": stock.rank,
            "股票代码": stock.code,
            "股票名称": stock.name,
            "最新价": stock.price,
            "总市值(亿)": stock.market_cap_billion,
            "净利润TTM(亿)": stock.net_profit_ttm_billion,
            "最近5日涨跌幅": f"{stock.five_day_change_pct:.2f}%",
            "所属行业": stock.industry,
        }
        for stock in result.stocks
    ]


def build_dataframe(result: SelectionResult):
    import pandas as pd

    return pd.DataFrame(result_to_records(result))


def export_result(result: SelectionResult, settings: SelectionSettings) -> dict[str, Path]:
    dataframe = build_dataframe(result)
    output_dir = ensure_directory(settings.output_dir)
    today = date.today().isoformat()

    csv_path = output_dir / "small_cap_stock.csv"
    excel_path = output_dir / "small_cap_stock.xlsx"
    daily_csv_path = output_dir / f"{today}_small_cap_stock.csv"
    daily_excel_path = output_dir / f"{today}_small_cap_stock.xlsx"

    dataframe.to_csv(csv_path, index=False, encoding="utf-8-sig")
    dataframe.to_csv(daily_csv_path, index=False, encoding="utf-8-sig")
    dataframe.to_excel(excel_path, index=False)
    dataframe.to_excel(daily_excel_path, index=False)

    return {
        "csv": csv_path,
        "excel": excel_path,
        "daily_csv": daily_csv_path,
        "daily_excel": daily_excel_path,
    }


def dataframe_to_csv_bytes(dataframe) -> bytes:
    return dataframe.to_csv(index=False, encoding="utf-8-sig").encode("utf-8-sig")


def dataframe_to_excel_bytes(dataframe) -> bytes:
    buffer = BytesIO()
    dataframe.to_excel(buffer, index=False)
    return buffer.getvalue()

