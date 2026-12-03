"""Тексты бота: коротко, до 3 строк. HTML parse mode."""
from __future__ import annotations

from html import escape as e

from .data import Data
from .db import STAGES
from .pricing import Estimate, days_label, money, rng

KIND = {"work": "Работа", "consult": "Консультация"}
LEAD_ST = {"new": "🆕 новая", "accepted": "✅ принята", "callback": "📞 перезвонить"}


def greet(d: Data) -> str:
    return f"👋 <b>{e(d.brand)}</b>: оклейка, полировка, керамика.\nЦена, запись или ваше авто в работе?"


def ask_model() -> str:
    return "🚗 Марка и модель? Напишите, например <b>belgee x50</b>"


def pick_package(d: Data, cls: str, car: str | None) -> str:
    c = d.pricing.cls(cls)
    head = f"<b>{e(car)}</b>: класс {cls}, {e(c['hint'])}." if car else f"Класс {cls}."
    return head + "\nЧто делаем?"


def price_result(d: Data, car: str, pkg: dict, est: Estimate) -> str:
    return (f"<b>{e(car)} · {e(pkg['name'].lower())}</b>\n"
            f"💰 <b>{rng(est.price)}</b>\n"
            f"⏱ {days_label(est.days)} · {e(pkg['what'].lower())}\n"
            f"<i>Примерно. Точно - после осмотра.</i>")


def ask_day() -> str:
    return "Свободные дни 👇\n<i>Время подтвердит мастер</i>"


def ask_phone() -> str:
    return "Ваш номер - мастер перезвонит. Нажмите кнопку внизу 👇"


def lead_done(d: Data, lead: dict) -> str:
    return (f"✅ <b>Заявка №{lead['id']}</b>: {e(lead['car'] or 'авто')}, {e(lead_what(lead, d))}, {e(lead['day'])}.\n"
            "📸 Фото каждого этапа придут сюда.")


def lead_what(lead: dict, d: Data | None = None) -> str:
    if lead["kind"] == "consult":
        return "консультация"
    names = []
    if d:
        names = [d.pricing.package(p)["name"] for p in lead["packages"] if d.pricing.package(p)]
    return ", ".join(names).lower() if names else "работа"


def lead_card(d: Data, lead: dict) -> str:
    src = {"site": "с сайта", "bot": "из бота"}.get(lead["source"], lead["source"])
    lines = [f"📥 <b>Заявка №{lead['id']}</b> ({src})",
             f"Авто: {e(lead['car'] or '-')}",
             f"Что: {e(KIND.get(lead['kind'], lead['kind']))}, {e(lead_what(lead, d))}"]
    if lead["estimate"]:
        lines.append(f"Цена: {e(lead['estimate'])}")
    if lead["day"]:
        lines.append(f"День: {e(lead['day'])}")
    lines.append(f"Клиент: {e(lead['name'])}, {e(lead['phone'])}")
    if lead["comment"]:
        lines.append(f"💬 {e(lead['comment'])}")
    lines.append(f"Статус: {LEAD_ST.get(lead['status'], lead['status'])}")
    if lead["user_id"]:
        lines.append("✈️ Клиент в боте: фотоотчёт уйдёт ему")
    return "\n".join(lines)


def bar(done: int) -> str:
    return "▰" * done + "▱" * (STAGES - done)


def order_card(d: Data, o: dict, counts: list[int] | None = None) -> str:
    lines = [f"🚗 <b>{e(o['car'])}</b> · заказ №{o['no']}", f"{bar(o['done'])} {o['done']}/{STAGES}"]
    for i, s in enumerate(d.stages):
        mark = "✅" if i < o["done"] else ("▶️" if i == o["done"] else "▫️")
        n = f" · {counts[i]} фото" if counts and counts[i] else ""
        lines.append(f"{mark} {s['name']}{n}")
    return "\n".join(lines)


def master_panel(n_leads: int, n_orders: int) -> str:
    return f"🛠 <b>Панель мастера</b>\nНовые заявки: {n_leads} · авто в работе: {n_orders}"


def stage_ask(d: Data, o: dict) -> str:
    s = d.stages[o["done"]]
    return (f"📸 Этап {s['n']}/{STAGES}: <b>{e(s['name'])}</b>\n"
            "Пришлите фото или видео, затем «Отправить клиенту».")


def stage_caption(d: Data, o: dict, stage: int) -> str:
    s = d.stages[stage]
    if stage == STAGES - 1:
        return f"🎉 <b>Этап {STAGES}/{STAGES}: {e(o['car'])} готова!</b>\nМожно забирать. Доставку организуем сами."
    return f"<b>Этап {s['n']}/{STAGES}: {e(s['short'])} ✅</b>\n{e(s['text'])}"


def accepted(o: dict) -> str:
    return f"🚗 {e(o['car'])} принята в работу, заказ №{o['no']}.\nФото этапов будут приходить сюда."


def care(d: Data, film: bool) -> str:
    items = d.cfg["care"]["film" if film else "ceramic"]
    return "📋 <b>Памятка по уходу</b>\n" + "\n".join(f"✔️ {e(x)}" for x in items)


def review() -> str:
    return "Будем рады отзыву 🙏\n<i>Это 1 минута</i>"


def reminder_planned(d: Data) -> str:
    months = round(d.cfg["reminderDays"] / 30)
    return f"🔔 Через {months} месяца напомним про осмотр плёнки."


def reminder(o: dict) -> str:
    return f"🔔 Прошло 3 месяца с работ по {e(o['car'])}.\nЗаезжайте на осмотр плёнки и покрытия?"


def contacts(d: Data) -> str:
    c = d.cfg
    return f"📍 {e(c['fullAddress'])}\n🕘 {e(c['hours'])}\n📞 {e(c['phone'])}"


def history_empty() -> str:
    return "Пока нет авто в работе.\nЗапишитесь - этапы будут приходить сюда."


def price_from(pkg: dict, cls: str) -> str:
    return f"{pkg['name']} · от {money(pkg['prices'][cls][0])}"
