from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path


@dataclass(slots=True)
class SelectionSettings:
    market_cap_limit_billion: float = 20.0
    max_workers: int = 10
    request_timeout_seconds: int = 10
    retry_attempts: int = 3
    output_dir: Path = field(default_factory=lambda: Path("output"))
    log_dir: Path = field(default_factory=lambda: Path("logs"))

