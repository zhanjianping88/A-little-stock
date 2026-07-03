# Small Cap Selector Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Build a plugin-based A-share small-cap stock selector that pulls EastMoney public data, filters eligible main-board stocks, computes TTM profit and recent 5-trading-day returns, exports CSV/Excel snapshots, and exposes a Streamlit UI.

**Architecture:** Use a `src/` Python package with a thin orchestration layer, a reusable EastMoney HTTP client, stage-based filter plugins, and separate reporting/export helpers. Keep core business logic pure where possible so unit tests can validate filters, TTM math, and ranking independently from network access.

**Tech Stack:** Python 3.11+, requests, pandas, openpyxl, streamlit, unittest, logging

---

### Task 1: Bootstrap project skeleton

**Files:**
- Create: `pyproject.toml`
- Create: `.gitignore`
- Create: `README.md`
- Create: `docs/superpowers/plans/2026-07-03-small-cap-selector.md`

- [ ] **Step 1: Add project metadata and dependency declarations**
- [ ] **Step 2: Ignore local runtime artifacts such as `.venv/`, `logs/`, and `output/`**
- [ ] **Step 3: Add a short repository README describing the project goal**

### Task 2: Write failing tests for core behavior

**Files:**
- Create: `tests/test_filters.py`
- Create: `tests/test_finance.py`
- Create: `tests/test_market_data.py`
- Create: `tests/test_pipeline.py`

- [ ] **Step 1: Define expected quote filtering behavior for excluded boards, ST names, and delisting names**
- [ ] **Step 2: Define expected TTM calculation behavior for annual and quarterly reports**
- [ ] **Step 3: Define expected 5-trading-day change calculation behavior**
- [ ] **Step 4: Define end-to-end pipeline behavior using a fake EastMoney client**
- [ ] **Step 5: Run `python3 -m unittest discover -s tests -v` and confirm the suite fails before implementation**

### Task 3: Implement the domain model and plugin framework

**Files:**
- Create: `src/small_cap_stock/__init__.py`
- Create: `src/small_cap_stock/config.py`
- Create: `src/small_cap_stock/models.py`
- Create: `src/small_cap_stock/plugins/__init__.py`
- Create: `src/small_cap_stock/plugins/base.py`
- Create: `src/small_cap_stock/plugins/quote_filters.py`
- Create: `src/small_cap_stock/plugins/candidate_filters.py`
- Create: `src/small_cap_stock/plugins/result_plugins.py`

- [ ] **Step 1: Implement settings and dataclasses for quotes, finance reports, kline bars, candidates, and final rows**
- [ ] **Step 2: Implement stage-based plugin interfaces and default plugin registry**
- [ ] **Step 3: Implement quote-level exclusion plugins and candidate/result stage plugins**

### Task 4: Implement finance math and market helpers

**Files:**
- Create: `src/small_cap_stock/finance.py`
- Create: `src/small_cap_stock/market_data.py`
- Create: `src/small_cap_stock/utils.py`

- [ ] **Step 1: Implement TTM profit calculation from latest report plus required reference reports**
- [ ] **Step 2: Implement 5-trading-day return calculation from six daily kline rows**
- [ ] **Step 3: Implement retry and market-code helper utilities**

### Task 5: Implement the EastMoney client and selection pipeline

**Files:**
- Create: `src/small_cap_stock/client.py`
- Create: `src/small_cap_stock/pipeline.py`

- [ ] **Step 1: Implement a session-based EastMoney client with retry support and paginated finance fetching**
- [ ] **Step 2: Implement quote download, latest finance download, reference qdate download, and concurrent kline fetching**
- [ ] **Step 3: Implement the main selection runner with logging and plugin hooks**

### Task 6: Implement exports and user entrypoints

**Files:**
- Create: `src/small_cap_stock/reporting.py`
- Create: `src/small_cap_stock/cli.py`
- Create: `streamlit_app.py`

- [ ] **Step 1: Build DataFrame/export helpers for current and dated CSV/Excel outputs**
- [ ] **Step 2: Add a CLI entrypoint for daily execution**
- [ ] **Step 3: Add a Streamlit page with market-cap input, run button, result table, search, and download actions**

### Task 7: Verify and document runtime usage

**Files:**
- Modify: `README.md`

- [ ] **Step 1: Install missing dependencies if the environment lacks pandas/openpyxl/streamlit**
- [ ] **Step 2: Run `python3 -m unittest discover -s tests -v` until green**
- [ ] **Step 3: Run the selector help entrypoint and confirm imports succeed**
- [ ] **Step 4: Update the README with quick-start commands**

