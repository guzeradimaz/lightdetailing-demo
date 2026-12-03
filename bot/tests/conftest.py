import sys
from dataclasses import replace
from pathlib import Path

import pytest

BOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BOT))

from ld_bot.config import Settings  # noqa: E402
from ld_bot.data import load_data  # noqa: E402

ADMIN = 1000


@pytest.fixture
def settings(tmp_path):
    return Settings(admin_ids=frozenset({ADMIN}), db_path=tmp_path / "t.db", demo_stage_delay=0, lead_limit=3)


@pytest.fixture
def data(settings):
    return load_data(settings.data_dir)


@pytest.fixture
def make_settings(settings):
    return lambda **kw: replace(settings, **kw)
