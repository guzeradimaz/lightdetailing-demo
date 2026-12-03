"""HTTP API для сайта: POST <prefix>/lead, GET <prefix>/health.

Сайт шлёт заявку на относительный ../api/lead, то есть https://guzerchuk.site/demo/lightdetailing/api/lead.
nginx: location /demo/lightdetailing/api/ { proxy_pass http://127.0.0.1:8813; }
"""
from __future__ import annotations

import json
import logging
import re
import time
from collections import defaultdict, deque
from datetime import date
from typing import Awaitable, Callable

from aiohttp import web

from .config import Settings
from .data import Data
from .db import DB
from .keyboards import day_label

log = logging.getLogger(__name__)
MAX_BODY = 8 * 1024
NotifyFn = Callable[[dict], Awaitable[None]]


class LeadError(ValueError):
    pass


class RateLimiter:
    def __init__(self, limit: int, window: float):
        self.limit, self.window = limit, window
        self.hits: dict[str, deque[float]] = defaultdict(deque)

    def allow(self, key: str, now: float | None = None) -> bool:
        now = time.monotonic() if now is None else now
        q = self.hits[key]
        while q and now - q[0] > self.window:
            q.popleft()
        if len(q) >= self.limit:
            return False
        q.append(now)
        return True


def clean_lead(data: Data, body: dict) -> dict:
    """Проверка и нормализация заявки с сайта. Цену пересчитываем на сервере, клиенту не верим."""
    if not isinstance(body, dict):
        raise LeadError("bad body")
    name = str(body.get("name", "")).strip()[:60]
    phone = str(body.get("phone", "")).strip()[:20]
    if len(name) < 2:
        raise LeadError("name")
    if not 9 <= len(re.sub(r"\D", "", phone)) <= 15:
        raise LeadError("phone")
    kind = body.get("kind") if body.get("kind") in ("work", "consult") else "work"
    p = data.pricing
    mid = str(body.get("model", ""))
    model = p.model(mid)
    cls = model["class"] if model else (mid[6:] if mid.startswith("class-") and p.cls(mid[6:]) else "")
    car = p.car_name(model) if model else (f"класс {cls}" if cls else "")
    pkgs = [x for x in body.get("packages") or [] if isinstance(x, str) and p.package(x)][:5]
    extras = [x for x in body.get("extras") or [] if isinstance(x, str) and any(e["id"] == x for e in p.extras)][:5]
    est = p.estimate(cls, pkgs, extras) if cls else None
    day = ""
    try:
        day = day_label(date.fromisoformat(str(body.get("day", ""))[:10]))
    except ValueError:
        pass
    return {"kind": kind, "name": name, "phone": phone, "car": car, "cls": cls, "packages": pkgs, "extras": extras,
            "estimate": f"{est.price[0]}-{est.price[1]} BYN" if est else "", "day": day,
            "comment": str(body.get("comment", "")).strip()[:500]}


def create_app(settings: Settings, data: Data, db: DB, notify: NotifyFn) -> web.Application:
    limiter = RateLimiter(settings.lead_limit, settings.lead_window)
    pre = settings.api_prefix

    async def health(_: web.Request) -> web.Response:
        return web.json_response({"ok": True})

    async def lead(request: web.Request) -> web.Response:
        if request.content_length and request.content_length > MAX_BODY:
            return web.json_response({"ok": False, "error": "too big"}, status=413)
        ip = (request.headers.get("X-Real-IP") if settings.trust_proxy else None) or request.remote or "?"
        try:
            body = json.loads(await request.text())
        except (ValueError, UnicodeDecodeError):
            return web.json_response({"ok": False, "error": "json"}, status=400)
        if isinstance(body, dict) and body.get("website"):  # honeypot: делаем вид, что всё хорошо
            return web.json_response({"ok": True, "id": 0})
        if not limiter.allow(ip):
            return web.json_response({"ok": False, "error": "rate"}, status=429)
        try:
            fields = clean_lead(data, body)
        except LeadError as e:
            return web.json_response({"ok": False, "error": str(e)}, status=400)
        row = db.add_lead(source="site", **fields)
        try:
            await notify(row)
        except Exception as e:  # noqa: BLE001
            log.warning("notify lead %s: %s", row["id"], e)
        return web.json_response({"ok": True, "id": row["id"]})

    app = web.Application(client_max_size=MAX_BODY)
    app.router.add_get(f"{pre}/health", health)
    app.router.add_post(f"{pre}/lead", lead)
    return app
