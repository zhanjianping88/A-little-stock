from __future__ import annotations

import argparse

from small_cap_stock.client import EastMoneyClient
from small_cap_stock.config import SelectionSettings
from small_cap_stock.pipeline import SelectionRunner
from small_cap_stock.reporting import export_result
from small_cap_stock.utils import configure_logging


def main() -> None:
    parser = argparse.ArgumentParser(description="A-share small-cap stock selector powered by EastMoney")
    parser.add_argument("--market-cap-limit", type=float, default=20.0, help="Maximum total market cap in billion CNY")
    parser.add_argument("--max-workers", type=int, default=10, help="Maximum thread count for concurrent fetches")
    args = parser.parse_args()

    settings = SelectionSettings(
        market_cap_limit_billion=args.market_cap_limit,
        max_workers=args.max_workers,
    )
    configure_logging(settings.log_dir)

    runner = SelectionRunner(client=EastMoneyClient(settings=settings), settings=settings)
    result = runner.run()
    output_paths = export_result(result, settings)

    print(f"筛选完成，共 {result.total_selected} 只股票")
    print(f"CSV: {output_paths['csv']}")
    print(f"Excel: {output_paths['excel']}")


if __name__ == "__main__":
    main()

