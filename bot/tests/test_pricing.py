import json

import pytest

from ld_bot.pricing import days_label, money, rng
from tests.conftest import BOT

ROOT = BOT.parent


@pytest.mark.parametrize("name", ["pricing.json", "config.json"])
def test_bot_copy_equals_site_data(name):
    # единый источник: web/data, бот и эмулятор держат копии (npm run export обновляет обе)
    src = json.loads((ROOT / "web" / "data" / name).read_text("utf-8"))
    assert json.loads((BOT / "data" / name).read_text("utf-8")) == src
    assert json.loads((ROOT / "public" / "data" / name).read_text("utf-8")) == src


def test_examples_match_site_formula(data):
    p = data.pricing
    assert p.examples
    for ex in p.examples:
        est = p.estimate(p.model(ex["model"])["class"], ex["packages"], ex["extras"])
        assert list(est.price) == ex["price"] and list(est.days) == ex["days"], ex


def test_matrix_complete_and_about_60_models(data):
    p = data.pricing
    classes = {c["id"] for c in p.classes}
    assert classes == set("ABCDE")
    assert 60 <= len(p.models) <= 90
    assert all(m["class"] in classes for m in p.models)
    for pkg in p.packages:
        assert set(pkg["prices"]) == classes
        assert all(lo < hi for lo, hi in pkg["prices"].values())
    assert "примерн" in p.note.lower() and p.currency == "BYN"


@pytest.mark.parametrize("q,expect", [
    ("belgee x50", "belgee-x50"), ("белджи х50", "belgee-x50"), ("X50", "belgee-x50"),
    ("монжаро", "geely-monjaro"), ("lixiang l9", "lixiang-l9"), ("audi a8", "audi-a8"),
])
def test_search(data, q, expect):
    assert data.pricing.search(q)[0]["id"] == expect


def test_search_empty(data):
    assert data.pricing.search("   ") == [] and data.pricing.search("запорожец") == []


def test_labels():
    assert money(1200) == "1 200" and rng((1200, 1600)) == "1 200-1 600 BYN"
    assert days_label((1, 2)) == "1-2 дня" and days_label((5, 8)) == "5-8 дней" and days_label((1, 1)) == "1 день"


def test_extras_only_and_nothing(data):
    p = data.pricing
    assert p.estimate("C", [], []) is None
    est = p.estimate("C", [], ["antirain"])
    assert est.price == (60, 90) and est.days == (1, 1)
