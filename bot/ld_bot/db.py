"""SQLite: пользователи, заявки, заказы (авто в работе) и медиа по этапам."""
from __future__ import annotations

import json
import sqlite3
from datetime import datetime, timedelta
from pathlib import Path

SCHEMA = """
CREATE TABLE IF NOT EXISTS users(
  id INTEGER PRIMARY KEY, name TEXT, phone TEXT, demo_admin INTEGER DEFAULT 0, created TEXT);
CREATE TABLE IF NOT EXISTS leads(
  id INTEGER PRIMARY KEY AUTOINCREMENT, source TEXT, kind TEXT, user_id INTEGER, name TEXT, phone TEXT,
  car TEXT, cls TEXT, packages TEXT, extras TEXT, estimate TEXT, day TEXT, comment TEXT,
  status TEXT DEFAULT 'new', created TEXT);
CREATE TABLE IF NOT EXISTS orders(
  no INTEGER PRIMARY KEY AUTOINCREMENT, user_id INTEGER, car TEXT, film INTEGER DEFAULT 1, lead_id INTEGER,
  done INTEGER DEFAULT 0, created TEXT, done_at TEXT, remind_at TEXT, reminded INTEGER DEFAULT 0);
CREATE TABLE IF NOT EXISTS stage_media(
  id INTEGER PRIMARY KEY AUTOINCREMENT, order_no INTEGER, stage INTEGER, kind TEXT, file_id TEXT,
  sent INTEGER DEFAULT 0, created TEXT);
"""
STAGES = 5
FIRST_ORDER_NO = 214  # демо-номера заказов начинаются не с 1
FIRST_LEAD_ID = 57


def _now() -> str:
    return datetime.now().isoformat(timespec="seconds")


class DB:
    def __init__(self, path: Path | str):
        self.c = sqlite3.connect(str(path))
        self.c.row_factory = sqlite3.Row
        self.c.executescript(SCHEMA)
        for table, start in (("orders", FIRST_ORDER_NO - 1), ("leads", FIRST_LEAD_ID - 1)):
            if not self.c.execute("SELECT 1 FROM sqlite_sequence WHERE name=?", (table,)).fetchone():
                self.c.execute("INSERT INTO sqlite_sequence(name, seq) VALUES(?, ?)", (table, start))
        self.c.commit()

    # users
    def ensure_user(self, uid: int, name: str = "") -> None:
        self.c.execute("INSERT OR IGNORE INTO users(id, name, created) VALUES(?,?,?)", (uid, name, _now()))
        self.c.commit()

    def set_phone(self, uid: int, phone: str, name: str = "") -> None:
        self.ensure_user(uid, name)
        self.c.execute("UPDATE users SET phone=?, name=COALESCE(NULLIF(?,''), name) WHERE id=?", (phone, name, uid))
        self.c.commit()

    def user(self, uid: int) -> dict | None:
        r = self.c.execute("SELECT * FROM users WHERE id=?", (uid,)).fetchone()
        return dict(r) if r else None

    def set_demo_admin(self, uid: int, on: bool) -> None:
        self.ensure_user(uid)
        self.c.execute("UPDATE users SET demo_admin=? WHERE id=?", (1 if on else 0, uid))
        self.c.commit()

    def is_demo_admin(self, uid: int) -> bool:
        r = self.c.execute("SELECT demo_admin FROM users WHERE id=?", (uid,)).fetchone()
        return bool(r and r[0])

    def demo_admins(self) -> list[int]:
        return [r[0] for r in self.c.execute("SELECT id FROM users WHERE demo_admin=1")]

    # leads
    def add_lead(self, *, source: str, kind: str, name: str, phone: str, user_id: int | None = None, car: str = "",
                 cls: str = "", packages: list[str] | None = None, extras: list[str] | None = None,
                 estimate: str = "", day: str = "", comment: str = "") -> dict:
        cur = self.c.execute(
            "INSERT INTO leads(source, kind, user_id, name, phone, car, cls, packages, extras, estimate, day, comment, created)"
            " VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?)",
            (source, kind, user_id, name, phone, car, cls, json.dumps(packages or []), json.dumps(extras or []),
             estimate, day, comment, _now()))
        self.c.commit()
        return self.lead(cur.lastrowid)

    def lead(self, lid: int) -> dict | None:
        r = self.c.execute("SELECT * FROM leads WHERE id=?", (lid,)).fetchone()
        if not r:
            return None
        d = dict(r)
        d["packages"], d["extras"] = json.loads(d["packages"] or "[]"), json.loads(d["extras"] or "[]")
        return d

    def set_lead_status(self, lid: int, status: str) -> dict | None:
        self.c.execute("UPDATE leads SET status=? WHERE id=?", (status, lid))
        self.c.commit()
        return self.lead(lid)

    def open_leads(self, limit: int = 5) -> list[dict]:
        rows = self.c.execute("SELECT id FROM leads WHERE status!='accepted' ORDER BY id DESC LIMIT ?", (limit,))
        return [self.lead(r[0]) for r in rows]

    # orders
    def add_order(self, car: str, user_id: int | None, film: bool = True, lead_id: int | None = None) -> dict:
        cur = self.c.execute("INSERT INTO orders(user_id, car, film, lead_id, created) VALUES(?,?,?,?,?)",
                             (user_id, car, 1 if film else 0, lead_id, _now()))
        self.c.commit()
        return self.order(cur.lastrowid)

    def order(self, no: int) -> dict | None:
        r = self.c.execute("SELECT * FROM orders WHERE no=?", (no,)).fetchone()
        return dict(r) if r else None

    def orders_of(self, uid: int) -> list[dict]:
        return [dict(r) for r in self.c.execute("SELECT * FROM orders WHERE user_id=? ORDER BY no DESC LIMIT 5", (uid,))]

    def active_orders(self) -> list[dict]:
        return [dict(r) for r in self.c.execute("SELECT * FROM orders WHERE done<? ORDER BY no", (STAGES,))]

    def add_media(self, no: int, stage: int, kind: str, file_id: str) -> int:
        self.c.execute("INSERT INTO stage_media(order_no, stage, kind, file_id, created) VALUES(?,?,?,?,?)",
                       (no, stage, kind, file_id, _now()))
        self.c.commit()
        return self.c.execute("SELECT COUNT(*) FROM stage_media WHERE order_no=? AND stage=?", (no, stage)).fetchone()[0]

    def media(self, no: int, stage: int) -> list[dict]:
        return [dict(r) for r in self.c.execute(
            "SELECT kind, file_id FROM stage_media WHERE order_no=? AND stage=? ORDER BY id LIMIT 10", (no, stage))]

    def advance(self, no: int, remind_days: int, now: datetime | None = None) -> dict:
        """Этап закрыт: done+1. После 5-го - дата выдачи и дата напоминания."""
        o = self.order(no)
        done = min(STAGES, o["done"] + 1)
        if done == STAGES:
            now = now or datetime.now()
            self.c.execute("UPDATE orders SET done=?, done_at=?, remind_at=? WHERE no=?",
                           (done, now.isoformat(timespec="seconds"),
                            (now + timedelta(days=remind_days)).isoformat(timespec="seconds"), no))
        else:
            self.c.execute("UPDATE orders SET done=? WHERE no=?", (done, no))
        self.c.commit()
        return self.order(no)

    def due_reminders(self, now: datetime | None = None) -> list[dict]:
        now = (now or datetime.now()).isoformat(timespec="seconds")
        return [dict(r) for r in self.c.execute(
            "SELECT * FROM orders WHERE remind_at IS NOT NULL AND reminded=0 AND remind_at<=? AND user_id IS NOT NULL", (now,))]

    def mark_reminded(self, no: int) -> None:
        self.c.execute("UPDATE orders SET reminded=1 WHERE no=?", (no,))
        self.c.commit()

    def force_reminders(self, uid: int) -> int:
        """/demo_remind: все готовые заказы пользователя - «напомнить сейчас»."""
        cur = self.c.execute("UPDATE orders SET remind_at=?, reminded=0 WHERE user_id=? AND done=?",
                             ("2000-01-01T00:00:00", uid, STAGES))
        self.c.commit()
        return cur.rowcount

    def reset_user(self, uid: int) -> None:
        nos = [r[0] for r in self.c.execute("SELECT no FROM orders WHERE user_id=?", (uid,))]
        self.c.executemany("DELETE FROM stage_media WHERE order_no=?", [(n,) for n in nos])
        self.c.execute("DELETE FROM orders WHERE user_id=?", (uid,))
        self.c.execute("DELETE FROM leads WHERE user_id=?", (uid,))
        self.c.execute("UPDATE users SET demo_admin=0, phone=NULL WHERE id=?", (uid,))
        self.c.commit()
