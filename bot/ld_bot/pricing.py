"""Расчёт цены и срока. Та же формула, что в web/lib/pricing.ts и в эмуляторе public/bot/."""
from __future__ import annotations

import re
from dataclasses import dataclass

Range = tuple[int, int]


def norm(s: str) -> str:
    return re.sub(r"[^a-zа-я0-9]+", " ", s.lower().replace("ё", "е")).strip()


def money(n: int) -> str:
    return f"{n:,}".replace(",", " ")


def rng(r: Range) -> str:
    return f"{money(r[0])}-{money(r[1])} BYN"


def plural(n: int, one: str, few: str, many: str) -> str:
    m10, m100 = n % 10, n % 100
    if m10 == 1 and m100 != 11:
        return one
    if 2 <= m10 <= 4 and not 12 <= m100 <= 14:
        return few
    return many


def days_label(r: Range) -> str:
    if r[0] == r[1]:
        return f"{r[0]} {plural(r[0], 'день', 'дня', 'дней')}"
    return f"{r[0]}-{r[1]} {plural(r[1], 'день', 'дня', 'дней')}"


@dataclass(frozen=True)
class Estimate:
    price: Range
    days: Range


class Pricing:
    def __init__(self, raw: dict):
        self.raw = raw
        self.currency: str = raw["currency"]
        self.note: str = raw["note"]
        self.classes: list[dict] = raw["classes"]
        self.packages: list[dict] = raw["packages"]
        self.extras: list[dict] = raw["extras"]
        self.rules: dict = raw["rules"]
        self.models: list[dict] = raw["models"]
        self.popular: list[str] = raw["popular"]
        self.examples: list[dict] = raw.get("examples", [])
        self._by_id = {m["id"]: m for m in self.models}

    def model(self, mid: str) -> dict | None:
        return self._by_id.get(mid)

    def package(self, pid: str) -> dict | None:
        return next((p for p in self.packages if p["id"] == pid), None)

    def cls(self, cid: str) -> dict | None:
        return next((c for c in self.classes if c["id"] == cid), None)

    @staticmethod
    def car_name(m: dict) -> str:
        return f"{m['brand']} {m['name']}"

    def search(self, q: str, limit: int = 9) -> list[dict]:
        parts = norm(q).split()
        if not parts:
            return []
        out = []
        for m in self.models:
            h0 = norm(" ".join([m["brand"], m["name"], *m.get("aliases", [])]))
            h = h0 + " " + h0.replace(" ", "")
            if all(t in h or t.replace("х", "x") in h for t in parts):
                out.append(m)
        return out[:limit]

    def estimate(self, cls: str, package_ids: list[str], extra_ids: list[str] | None = None) -> Estimate | None:
        pkgs = [p for p in self.packages if p["id"] in package_ids]
        extras = [x for x in self.extras if x["id"] in (extra_ids or [])]
        if not pkgs and not extras:
            return None
        lines = [tuple(p["prices"][cls]) for p in pkgs] + [tuple(x["price"]) for x in extras]
        price = (sum(r[0] for r in lines), sum(r[1] for r in lines))
        lo = max((p["days"][0] for p in pkgs), default=1)
        hi = (
            max((p["days"][1] for p in pkgs), default=1)
            + max(0, len(pkgs) - 1) * self.rules["daysExtraPerPackage"]
            + sum(x.get("days", 0) for x in extras)
        )
        return Estimate(price, (lo, max(lo, hi)))
