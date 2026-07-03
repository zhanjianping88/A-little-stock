from __future__ import annotations

import sys
from pathlib import Path

import streamlit as st

ROOT_DIR = Path(__file__).resolve().parent
SRC_DIR = ROOT_DIR / "src"
src_path = str(SRC_DIR)
if src_path not in sys.path:
    sys.path.insert(0, src_path)

from small_cap_stock.client import EastMoneyClient
from small_cap_stock.config import SelectionSettings
from small_cap_stock.pipeline import SelectionRunner
from small_cap_stock.reporting import build_dataframe, dataframe_to_csv_bytes, dataframe_to_excel_bytes, export_result
from small_cap_stock.utils import configure_logging


st.set_page_config(page_title="A股小市值选股", layout="wide")
st.caption("公众号：剑平的财富自由")
st.title("A股小市值选股")

market_cap_limit = st.number_input("市值上限（亿元）", min_value=1.0, value=20.0, step=1.0)

if "result_df" not in st.session_state:
    st.session_state["result_df"] = None
    st.session_state["result_count"] = 0

if st.button("开始选股", type="primary"):
    settings = SelectionSettings(market_cap_limit_billion=float(market_cap_limit))
    configure_logging(settings.log_dir)
    runner = SelectionRunner(client=EastMoneyClient(settings=settings), settings=settings)
    with st.spinner("正在获取东方财富数据并筛选股票..."):
        result = runner.run()
        export_result(result, settings)
        dataframe = build_dataframe(result)
    st.session_state["result_df"] = dataframe
    st.session_state["result_count"] = result.total_selected

if st.session_state["result_df"] is not None:
    dataframe = st.session_state["result_df"]
    st.success(f"共筛选：{st.session_state['result_count']}只股票")

    search_text = st.text_input("搜索股票代码、名称或行业", value="")
    filtered_dataframe = dataframe
    if search_text:
        mask = (
            dataframe["股票代码"].astype(str).str.contains(search_text, case=False, na=False)
            | dataframe["股票名称"].astype(str).str.contains(search_text, case=False, na=False)
            | dataframe["所属行业"].astype(str).str.contains(search_text, case=False, na=False)
        )
        filtered_dataframe = dataframe[mask]

    col_csv, col_excel = st.columns(2)
    with col_csv:
        st.download_button(
            label="下载 CSV",
            data=dataframe_to_csv_bytes(filtered_dataframe),
            file_name="small_cap_stock.csv",
            mime="text/csv",
        )
    with col_excel:
        st.download_button(
            label="下载 Excel",
            data=dataframe_to_excel_bytes(filtered_dataframe),
            file_name="small_cap_stock.xlsx",
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        )

    st.dataframe(filtered_dataframe, use_container_width=True, hide_index=True)
