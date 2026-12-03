from __future__ import annotations

import os
from dataclasses import dataclass, field
from pathlib import Path

from dotenv import load_dotenv

BOT_DIR = Path(__file__).resolve().parent.parent


def _ids(raw: str) -> frozenset[int]:
    return frozenset(int(x) for x in raw.replace(" ", "").split(",") if x.strip().lstrip("-").isdigit())


def _path(raw: str | None, default: Path) -> Path:
    p = Path(raw) if raw else default
    return p if p.is_absolute() else (BOT_DIR / p).resolve()


@dataclass(frozen=True)
class Settings:
    bot_token: str = ""
    admin_ids: frozenset[int] = field(default_factory=frozenset)
    demo_mode: bool = True
    data_dir: Path = BOT_DIR / "data"
    assets_dir: Path = BOT_DIR / "assets"
    db_path: Path = BOT_DIR / "lightdetailing.db"
    http_host: str = "127.0.0.1"
    http_port: int = 8812
    api_prefix: str = "/demo/lightdetailing/api"
    trust_proxy: bool = True
    lead_limit: int = 5
    lead_window: int = 600
    reminder_check_sec: int = 600  # как часто планировщик ищет созревшие напоминания
    demo_stage_delay: float = 2.0  # пауза между этапами в /demo_order


def load_settings(env_file: str | os.PathLike | None = None) -> Settings:
    load_dotenv(env_file or BOT_DIR / ".env")
    e = os.environ.get
    return Settings(
        bot_token=(e("BOT_TOKEN") or "").strip(),
        admin_ids=_ids(e("ADMIN_IDS") or ""),
        demo_mode=(e("DEMO_MODE") or "1") == "1",
        data_dir=_path(e("DATA_DIR"), BOT_DIR / "data"),
        assets_dir=_path(e("ASSETS_DIR"), BOT_DIR / "assets"),
        db_path=_path(e("DB_PATH"), BOT_DIR / "lightdetailing.db"),
        http_host=e("HTTP_HOST") or "127.0.0.1",
        http_port=int(e("HTTP_PORT") or 8812),
        api_prefix=(e("API_PREFIX") or "/demo/lightdetailing/api").rstrip("/"),
        trust_proxy=(e("TRUST_PROXY") or "1") == "1",
        lead_limit=int(e("LEAD_LIMIT") or 5),
        lead_window=int(e("LEAD_WINDOW") or 600),
        reminder_check_sec=int(e("REMINDER_CHECK_SEC") or 600),
        demo_stage_delay=float(e("DEMO_STAGE_DELAY") or 2.0),
    )
