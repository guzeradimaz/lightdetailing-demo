from __future__ import annotations

from dataclasses import dataclass, field

from .config import Settings
from .data import Data
from .db import DB


@dataclass
class AppCtx:
    settings: Settings
    data: Data
    db: DB
    extra: dict = field(default_factory=dict)

    def is_admin(self, uid: int | None) -> bool:
        if uid is None:
            return False
        return uid in self.settings.admin_ids or (self.settings.demo_mode and self.db.is_demo_admin(uid))

    def admin_chat_ids(self) -> list[int]:
        ids = set(self.settings.admin_ids)
        if self.settings.demo_mode:
            ids.update(self.db.demo_admins())
        return sorted(ids)
