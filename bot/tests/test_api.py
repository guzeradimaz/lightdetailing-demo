import pytest

from ld_bot.api import create_app
from ld_bot.db import DB

PRE = "/demo/lightdetailing/api"


@pytest.fixture
async def client(aiohttp_client, settings, data):
    sent = []

    async def notify(lead):
        sent.append(lead)

    db = DB(settings.db_path)
    c = await aiohttp_client(create_app(settings, data, db, notify))
    c.sent, c.db = sent, db
    return c


async def test_health(client):
    r = await client.get(f"{PRE}/health")
    assert r.status == 200 and (await r.json())["ok"]


async def test_lead_recomputes_price(client):
    body = {"kind": "work", "name": "Ирина", "phone": "+375 29 111-22-33", "model": "belgee-x50",
            "packages": ["risk", "nope"], "extras": ["lights"], "estimate": "1 BYN", "day": "2026-12-05"}
    r = await client.post(f"{PRE}/lead", json=body)
    js = await r.json()
    assert r.status == 200 and js["ok"]
    lead = client.sent[0]
    assert lead["car"] == "Belgee X50" and lead["packages"] == ["risk"] and lead["extras"] == ["lights"]
    assert lead["estimate"] == "1350-1850 BYN"  # 1200-1600 + 150-250, клиентская цена игнорируется
    assert lead["day"] == "сб, 5.12" and lead["source"] == "site"


async def test_lead_by_class(client):
    r = await client.post(f"{PRE}/lead", json={"name": "Олег", "phone": "+375291112233", "model": "class-E", "packages": ["dryclean"]})
    assert r.status == 200 and client.sent[0]["car"] == "класс E" and client.sent[0]["estimate"] == "450-600 BYN"


@pytest.mark.parametrize("body", [{"name": "Я", "phone": "+375291112233"}, {"name": "Ира", "phone": "123"}])
async def test_lead_validation(client, body):
    r = await client.post(f"{PRE}/lead", json=body)
    assert r.status == 400 and client.sent == []


async def test_honeypot_and_rate_limit(client):
    r = await client.post(f"{PRE}/lead", json={"name": "Бот", "phone": "+375291112233", "website": "x"})
    assert r.status == 200 and client.sent == []
    ok = {"name": "Ира", "phone": "+375291112233"}
    codes = [(await client.post(f"{PRE}/lead", json=ok)).status for _ in range(4)]
    assert codes == [200, 200, 200, 429]


async def test_bad_json(client):
    r = await client.post(f"{PRE}/lead", data="{oops", headers={"Content-Type": "application/json"})
    assert r.status == 400
