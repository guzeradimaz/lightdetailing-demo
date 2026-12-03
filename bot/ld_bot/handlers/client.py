from __future__ import annotations

import re
from datetime import date

from aiogram import Bot, F, Router
from aiogram.filters import Command, CommandStart
from aiogram.fsm.context import FSMContext
from aiogram.types import CallbackQuery, Message, ReplyKeyboardRemove

from .. import keyboards as K
from .. import texts as T
from ..context import AppCtx
from ..services import notify_admins, send_media
from ..states import Client

router = Router(name="client")


def today() -> date:  # подменяется в тестах
    return date.today()


async def show_menu(m: Message, ctx: AppCtx, state: FSMContext) -> None:
    await state.set_state(None)
    await m.answer(T.greet(ctx.data), reply_markup=K.main_menu())


@router.message(CommandStart())
async def start(m: Message, ctx: AppCtx, state: FSMContext) -> None:
    ctx.db.ensure_user(m.from_user.id, m.from_user.first_name or "")
    await state.clear()
    await show_menu(m, ctx, state)


@router.callback_query(F.data == "m:menu")
async def menu(c: CallbackQuery, ctx: AppCtx, state: FSMContext) -> None:
    await c.answer()
    await show_menu(c.message, ctx, state)


@router.message(Command("price"))
async def price_cmd(m: Message, ctx: AppCtx, state: FSMContext) -> None:
    await ask_model(m, ctx, state)


async def ask_model(m: Message, ctx: AppCtx, state: FSMContext) -> None:
    await state.set_state(Client.model)
    pop = [ctx.data.pricing.model(i) for i in ctx.data.pricing.popular[:6]]
    await m.answer(T.ask_model(), reply_markup=K.models([p for p in pop if p]))


@router.callback_query(F.data == "m:price")
async def price(c: CallbackQuery, ctx: AppCtx, state: FSMContext) -> None:
    await c.answer()
    await ask_model(c.message, ctx, state)


@router.callback_query(F.data == "m:classes")
async def classes(c: CallbackQuery, ctx: AppCtx) -> None:
    await c.answer()
    await c.message.answer("Какой кузов?", reply_markup=K.classes(ctx.data))


async def show_packages(m: Message, ctx: AppCtx, state: FSMContext) -> None:
    d = await state.get_data()
    await m.answer(T.pick_package(ctx.data, d["cls"], d.get("car")), reply_markup=K.packages(ctx.data, d["cls"]))


@router.callback_query(F.data.startswith("car:"))
async def pick_car(c: CallbackQuery, ctx: AppCtx, state: FSMContext) -> None:
    m = ctx.data.pricing.model(c.data[4:])
    await c.answer()
    if not m:
        return
    await state.set_state(None)
    await state.update_data(car=ctx.data.pricing.car_name(m), cls=m["class"])
    await show_packages(c.message, ctx, state)


@router.callback_query(F.data.startswith("cls:"))
async def pick_cls(c: CallbackQuery, ctx: AppCtx, state: FSMContext) -> None:
    await c.answer()
    if not ctx.data.pricing.cls(c.data[4:]):
        return
    await state.set_state(None)
    await state.update_data(car=None, cls=c.data[4:])
    await show_packages(c.message, ctx, state)


@router.callback_query(F.data == "m:packages")
async def again_packages(c: CallbackQuery, ctx: AppCtx, state: FSMContext) -> None:
    await c.answer()
    if (await state.get_data()).get("cls"):
        await show_packages(c.message, ctx, state)


@router.callback_query(F.data.startswith("pkg:"))
async def pick_pkg(c: CallbackQuery, ctx: AppCtx, state: FSMContext) -> None:
    await c.answer()
    d = await state.get_data()
    p = ctx.data.pricing.package(c.data[4:])
    if not p or not d.get("cls"):
        return
    est = ctx.data.pricing.estimate(d["cls"], [p["id"]])
    await state.update_data(pkg=p["id"], estimate=f"{est.price[0]}-{est.price[1]} BYN")
    car = d.get("car") or f"Класс {d['cls']}"
    await c.message.answer(T.price_result(ctx.data, car, p, est), reply_markup=K.after_price())


# booking
@router.message(Command("book"))
async def book_cmd(m: Message, state: FSMContext) -> None:
    await m.answer("Что записываем?", reply_markup=K.book_kind())


@router.callback_query(F.data == "m:book")
async def book(c: CallbackQuery, state: FSMContext) -> None:
    await c.answer()
    await state.update_data(pkg=None, estimate=None)
    await c.message.answer("Что записываем?", reply_markup=K.book_kind())


@router.callback_query(F.data.in_({"bk:work", "bk:consult"}))
async def book_kind(c: CallbackQuery, state: FSMContext) -> None:
    await c.answer()
    await state.update_data(kind=c.data[3:])
    await c.message.answer(T.ask_day(), reply_markup=K.days(today()))


@router.callback_query(F.data.startswith("day:"))
async def book_day(c: CallbackQuery, state: FSMContext) -> None:
    await c.answer()
    try:
        d = date.fromisoformat(c.data[4:])
    except ValueError:
        return
    await state.update_data(day=K.day_label(d))
    await state.set_state(Client.phone)
    await c.message.answer(T.ask_phone(), reply_markup=K.share_phone())


@router.message(Client.phone, F.contact | F.text)
async def got_phone(m: Message, ctx: AppCtx, state: FSMContext, bot: Bot) -> None:
    phone = m.contact.phone_number if m.contact else (m.text or "")
    if len(re.sub(r"\D", "", phone)) < 9:
        await m.answer("Не похоже на номер. Нажмите кнопку внизу 👇", reply_markup=K.share_phone())
        return
    d = await state.get_data()
    name = (m.contact.first_name if m.contact else None) or m.from_user.first_name or ""
    ctx.db.set_phone(m.from_user.id, phone, name)
    lead = ctx.db.add_lead(source="bot", kind=d.get("kind") or "work", name=name, phone=phone, user_id=m.from_user.id,
                           car=d.get("car") or (f"класс {d['cls']}" if d.get("cls") else ""), cls=d.get("cls") or "",
                           packages=[d["pkg"]] if d.get("pkg") else [], estimate=d.get("estimate") or "", day=d.get("day") or "")
    await state.set_state(None)
    await m.answer(T.lead_done(ctx.data, lead), reply_markup=ReplyKeyboardRemove())
    await m.answer("Чем ещё помочь?", reply_markup=K.main_menu())
    await notify_admins(bot, ctx, lead)


# my cars
@router.message(Command("cars"))
async def cars_cmd(m: Message, ctx: AppCtx) -> None:
    await my_cars(m, ctx, m.from_user.id)


@router.callback_query(F.data == "m:cars")
async def cars(c: CallbackQuery, ctx: AppCtx) -> None:
    await c.answer()
    await my_cars(c.message, ctx, c.from_user.id)


async def my_cars(m: Message, ctx: AppCtx, uid: int) -> None:
    orders = ctx.db.orders_of(uid)
    if not orders:
        await m.answer(T.history_empty(), reply_markup=K.kb([K.B(text="📅 Записаться", callback_data="m:book")], [K.MENU]))
        return
    for o in orders:
        counts = [len(ctx.db.media(o["no"], i)) for i in range(5)]
        await m.answer(T.order_card(ctx.data, o, counts), reply_markup=K.history(o))


@router.callback_query(F.data.startswith("ph:"))
async def stage_photos(c: CallbackQuery, ctx: AppCtx, bot: Bot) -> None:
    await c.answer()
    _, no, st = c.data.split(":")
    o = ctx.db.order(int(no))
    if not o or (o["user_id"] != c.from_user.id and not ctx.is_admin(c.from_user.id)) or int(st) >= o["done"]:
        return
    await send_media(bot, ctx, c.from_user.id, ctx.db.media(o["no"], int(st)), T.stage_caption(ctx.data, o, int(st)))


@router.callback_query(F.data == "m:contacts")
async def contacts(c: CallbackQuery, ctx: AppCtx) -> None:
    await c.answer()
    await c.message.answer(T.contacts(ctx.data), reply_markup=K.contacts(ctx.data))


# free text: model search (in Client.model state or whenever a model is recognised)
@router.message(F.text & ~F.text.startswith("/"))
async def text(m: Message, ctx: AppCtx, state: FSMContext) -> None:
    found = ctx.data.pricing.search(m.text)
    if await state.get_state() == Client.model.state or found:
        if not found:
            await m.answer("Не нашёл такую модель. Выберите размер кузова:", reply_markup=K.classes(ctx.data))
            return
        if len(found) == 1:
            await state.set_state(None)
            await state.update_data(car=ctx.data.pricing.car_name(found[0]), cls=found[0]["class"])
            await show_packages(m, ctx, state)
            return
        await m.answer(f"Нашёл {len(found)}:", reply_markup=K.models(found, extra=False))
        return
    await m.answer("Лучше всего я понимаю кнопки 🙂 Или напишите модель машины.", reply_markup=K.main_menu())
