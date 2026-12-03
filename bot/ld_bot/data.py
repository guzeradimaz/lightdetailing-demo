from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path

from .pricing import Pricing


@dataclass
class Data:
    pricing: Pricing
    cfg: dict

    @property
    def stages(self) -> list[dict]:
        return self.cfg["stages"]

    @property
    def brand(self) -> str:
        return self.cfg["brand"]


def load_data(data_dir: Path) -> Data:
    """pricing.json и config.json - копия web/data (единый источник, тест сверяет копии)."""
    pricing = json.loads((Path(data_dir) / "pricing.json").read_text("utf-8"))
    cfg = json.loads((Path(data_dir) / "config.json").read_text("utf-8"))
    return Data(Pricing(pricing), cfg)
