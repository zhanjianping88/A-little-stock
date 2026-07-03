from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Generic, TypeVar

from small_cap_stock.config import SelectionSettings


T = TypeVar("T")


class Plugin(ABC, Generic[T]):
    @abstractmethod
    def apply(self, items: list[T], settings: SelectionSettings) -> list[T]:
        raise NotImplementedError

