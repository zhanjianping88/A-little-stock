from __future__ import annotations

import logging
import time
from datetime import date
from pathlib import Path
from typing import Callable, TypeVar


LOGGER = logging.getLogger(__name__)
T = TypeVar("T")

MAIN_BOARD_PREFIXES = (
    "000",
    "001",
    "002",
    "003",
    "600",
    "601",
    "603",
    "605",
)


def is_main_board_code(code: str) -> bool:
    return code.startswith(MAIN_BOARD_PREFIXES)


def infer_market_from_code(code: str) -> int:
    if code.startswith(("600", "601", "603", "605", "688", "689")):
        return 1
    return 0


def build_secid(code: str, market: int | None = None) -> str:
    market_code = infer_market_from_code(code) if market is None else market
    return f"{market_code}.{code}"


def retry(operation: Callable[[], T], attempts: int = 3, delay_seconds: float = 0.5) -> T:
    last_error: Exception | None = None
    for attempt in range(1, attempts + 1):
        try:
            return operation()
        except Exception as exc:  # noqa: BLE001
            last_error = exc
            if attempt == attempts:
                break
            LOGGER.warning("Request failed on attempt %s/%s: %s", attempt, attempts, exc)
            time.sleep(delay_seconds * attempt)
    assert last_error is not None
    raise last_error


def ensure_directory(path: Path) -> Path:
    path.mkdir(parents=True, exist_ok=True)
    return path


def configure_logging(log_dir: Path) -> Path:
    ensure_directory(log_dir)
    log_path = log_dir / f"{date.today().isoformat()}.log"

    root_logger = logging.getLogger()
    root_logger.setLevel(logging.INFO)
    root_logger.handlers.clear()

    formatter = logging.Formatter("%(asctime)s | %(levelname)s | %(message)s")

    console_handler = logging.StreamHandler()
    console_handler.setFormatter(formatter)

    file_handler = logging.FileHandler(log_path, encoding="utf-8")
    file_handler.setFormatter(formatter)

    root_logger.addHandler(console_handler)
    root_logger.addHandler(file_handler)
    return log_path

