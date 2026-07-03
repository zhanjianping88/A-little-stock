# A股小市值选股系统

基于东方财富公开接口的插件化 A 股小市值选股系统。

## 目标

- 每日运行选出主板小市值股票
- 使用 Streamlit 展示结果
- 导出 CSV / Excel
- 保留每日历史快照
- 便于后续增加新的筛选插件

## 开发中

当前仓库正在从零搭建基础骨架与测试。

## 快速开始

```bash
python3 -m venv .venv
.venv/bin/pip install -e .
```

运行命令行选股：

```bash
.venv/bin/python -m small_cap_stock.cli --market-cap-limit 20 --max-workers 10
```

运行 Streamlit 页面：

```bash
.venv/bin/streamlit run streamlit_app.py
```

## 线上部署

推荐使用 Streamlit Community Cloud：

1. 将仓库推送到 GitHub。
2. 打开 [share.streamlit.io](https://share.streamlit.io)。
3. 点击 `Create app`。
4. 选择仓库、分支和入口文件 `streamlit_app.py`。
5. 在 Advanced settings 中选择 Python `3.12`。
6. 点击 `Deploy`。

部署时会自动读取根目录下的 `requirements.txt` 和 `.streamlit/config.toml`。

## 输出位置

- `output/small_cap_stock.csv`
- `output/small_cap_stock.xlsx`
- `output/YYYY-MM-DD_small_cap_stock.csv`
- `output/YYYY-MM-DD_small_cap_stock.xlsx`
- `logs/YYYY-MM-DD.log`

## GitHub 仓库建议

- 入口文件：`streamlit_app.py`
- 依赖文件：`requirements.txt`
- 推荐默认分支：`main`
