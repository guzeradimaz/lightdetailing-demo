from __future__ import annotations

from datetime import date, timedelta

from aiogram.types import InlineKeyboardButton as B
from aiogram.types import InlineKeyboardMarkup, KeyboardButton, ReplyKeyboardMarkup

from .data import Data
from .db import STAGES
from .texts import price_from

DOW = ["пн", "вт", "ср", "чт", "пт", "сб", "вс"]


def kb(*rows: list[B]) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(inline_keyboard=[list(r) for r in rows if r])


MENU = B(text="‹ Меню", callback_data="m:menu")


def main_menu() -> InlineKeyboardMarkup:
    return kb([B(text="💰 Рассчитать цену", callback_data="m:price")],
              [B(text="📅 Записаться", callback_data="m:book"), B(text="🚗 Мои авто", callback_data="m:cars")],
              [B(text="📍 Адрес и контакты", callback_data="m:contacts")])


def models(models: list[dict], extra: bool = True) -> InlineKeyboardMarkup:
    rows = [[B(text=m["name"], callback_data=f"car:{m['id']}") for m in models[i:i + 3]] for i in range(0, min(len(models), 9), 3)]
    if extra:
        rows.append([B(text="Выбрать размер кузова", callback_data="m:classes")])
    rows.append([MENU])
    return kb(*rows)


def classes(d: Data) -> InlineKeyboardMarkup:
    return kb(*[[B(text=f"{c['id']} · {c['hint']}", callback_data=f"cls:{c['id']}")] for c in d.pricing.classes], [MENU])


def packages(d: Data, cls: str) -> InlineKeyboardMarkup:
    rows = [[B(text=price_from(p, cls), callback_data=f"pkg:{p['id']}")] for p in d.pricing.packages]
    rows.append([B(text="‹ Другая машина", callback_data="m:price")])
    return kb(*rows)


def after_price() -> InlineKeyboardMarkup:
    return kb([B(text="📅 Записаться", callback_data="bk:work")],
              [B(text="Другой пакет", callback_data="m:packages"), MENU])


def book_kind() -> InlineKeyboardMarkup:
    return kb([B(text="🛠 Работу", callback_data="bk:work"), B(text="💬 Консультацию", callback_data="bk:consult")], [MENU])


def free_days(today: date, n: int = 4) -> list[date]:
    out, i = [], 1
    while len(out) < n:
        d = today + timedelta(days=i)
        if d.weekday() != 6:  # воскресенье не предлагаем (часы уточняются)
            out.append(d)
        i += 1
    return out


def day_label(d: date) -> str:
    return f"{DOW[d.weekday()]}, {d.day}.{d.month:02d}"


def days(today: date) -> InlineKeyboardMarkup:
    ds = free_days(today)
    rows = [[B(text=day_label(x), callback_data=f"day:{x.isoformat()}") for x in ds[i:i + 2]] for i in range(0, len(ds), 2)]
    return kb(*rows, [MENU])


def share_phone() -> ReplyKeyboardMarkup:
    return ReplyKeyboardMarkup(keyboard=[[KeyboardButton(text="📞 Отправить мой номер", request_contact=True)]],
                               resize_keyboard=True, one_time_keyboard=True)


def history(o: dict) -> InlineKeyboardMarkup:
    btns = [B(text=f"📷 {i + 1}", callback_data=f"ph:{o['no']}:{i}") for i in range(o["done"])]
    return kb(btns[:5], [MENU])


def review(d: Data) -> InlineKeyboardMarkup:
    g, y = d.cfg["ratings"]
    return kb([B(text="⭐ Google", url=g["url"]), B(text="⭐ Яндекс", url=y["url"])])


def contacts(d: Data) -> InlineKeyboardMarkup:
    from urllib.parse import quote
    return kb([B(text="Открыть на карте", url="https://yandex.by/maps/?text=" + quote(d.cfg["mapsQuery"]))],
              [B(text="Telegram студии", url=d.cfg["telegramUrl"])], [MENU])


# master
PANEL = B(text="‹ Панель", callback_data="a:panel")


def master_panel() -> InlineKeyboardMarkup:
    return kb([B(text="📥 Заявки", callback_data="a:leads"), B(text="🚗 Авто в работе", callback_data="a:orders")],
              [B(text="🧪 Демо-заказ с фото", callback_data="a:demo")])


def lead(lead: dict) -> InlineKeyboardMarkup | None:
    if lead["status"] == "accepted":
        return None
    return kb([B(text="✅ Принять авто", callback_data=f"lead:take:{lead['id']}"),
               B(text="📞 Перезвонить", callback_data=f"lead:call:{lead['id']}")])


def order(d: Data, o: dict) -> InlineKeyboardMarkup:
    rows = []
    if o["done"] < STAGES:
        s = d.stages[o["done"]]
        rows.append([B(text=f"📸 Этап {s['n']}/{STAGES}: {s['name']}", callback_data=f"st:{o['no']}")])
    rows.append([PANEL])
    return kb(*rows)


def upload(no: int, count: int) -> InlineKeyboardMarkup:
    rows = []
    if count:
        rows.append([B(text=f"✅ Отправить клиенту ({count})", callback_data=f"send:{no}")])
    rows.append([B(text="Отмена", callback_data=f"ord:{no}")])
    return kb(*rows)


def orders(os_: list[dict]) -> InlineKeyboardMarkup:
    return kb(*[[B(text=f"№{o['no']} · {o['car']} · {o['done']}/{STAGES}", callback_data=f"ord:{o['no']}")] for o in os_], [PANEL])


def ready(no: int) -> InlineKeyboardMarkup:
    return kb([B(text="🔔 Напомнить сейчас (демо)", callback_data=f"rem:{no}")], [PANEL])
