"""Режим мастера: заявки, авто в работе, фото этапов. Доступ: ADMIN_IDS или /demo_admin в демо-режиме."""
from __future__ import annotations

from aiogram import Bot, F, Router
from aiogram.filters import BaseFilter, Command
from aiogram.fsm.context import FSMContext
from aiogram.types import CallbackQuery, Message, TelegramObject

from .. import keyboards as K
from .. import texts as T
from ..context import AppCtx
from ..db import STAGES
from ..services import close_stage, send_reminder
from ..states import Master


class IsMaster(BaseFilter):
    async def __call__(self, event: TelegramObject, ctx: AppCtx) -> bool:
        user = getattr(event, "from_user", None)
        return ctx.is_admin(user.id if user else None)


router = Router(name="master")
router.message.filter(IsMaster())
router.callback_query.filter(IsMaster())


async def panel(m: Message, ctx: AppCtx) -> None:
    await m.answer(T.master_panel(len([l for l in ctx.db.open_leads(50) if l["status"] == "new"]), len(ctx.db.active_orders())),
                   reply_markup=K.master_panel())


@router.message(Command("admin"))
async def admin_cmd(m: Message, ctx: AppCtx, state: FSMContext) -> None:
    await state.set_state(None)
    await panel(m, ctx)


@router.callback_query(F.data == "a:panel")
async def admin_cb(c: CallbackQuery, ctx: AppCtx, state: FSMContext) -> None:
    await c.answer()
    await state.set_state(None)
    await panel(c.message, ctx)


@router.callback_query(F.data == "a:leads")
async def leads(c: CallbackQuery, ctx: AppCtx) -> None:
    await c.answer()
    ls = ctx.db.open_leads(3)
    if not ls:
        await c.message.answer("Новых заявок нет 👌", reply_markup=K.master_panel())
    for l in reversed(ls):
        await c.message.answer(T.lead_card(ctx.data, l), reply_markup=K.lead(l))


@router.callback_query(F.data.startswith("lead:call:"))
async def lead_call(c: CallbackQuery, ctx: AppCtx) -> None:
    l = ctx.db.set_lead_status(int(c.data.split(":")[2]), "callback")
    await c.answer("Отмечено")
    if l:
        await c.message.answer(f"📞 Перезвонить: <b>{l['name']}</b>, {l['phone']}", reply_markup=K.lead(l))


@router.callback_query(F.data.startswith("lead:take:"))
async def lead_take(c: CallbackQuery, ctx: AppCtx, bot: Bot) -> None:
    l = ctx.db.lead(int(c.data.split(":")[2]))
    if not l or l["status"] == "accepted":
        await c.answer("Уже принята")
        return
    await c.answer()
    ctx.db.set_lead_status(l["id"], "accepted")
    film = not l["packages"] or any((ctx.data.pricing.package(p) or {}).get("group") == "film" for p in l["packages"])
    o = ctx.db.add_order(l["car"] or "авто", l["user_id"], film, l["id"])
    await c.message.answer(f"Заказ <b>№{o['no']}</b> создан ✓" + ("\n<i>Клиенту ушло: «Авто принято в работу»</i>" if o["user_id"] else ""))
    if o["user_id"]:
        await bot.send_message(o["user_id"], T.accepted(o))
    await c.message.answer(T.order_card(ctx.data, o), reply_markup=K.order(ctx.data, o))


@router.callback_query(F.data == "a:orders")
async def orders(c: CallbackQuery, ctx: AppCtx) -> None:
    await c.answer()
    os_ = ctx.db.active_orders()
    await c.message.answer("Авто в работе:" if os_ else "Авто в работе нет.", reply_markup=K.orders(os_))


@router.callback_query(F.data.startswith("ord:"))
async def order(c: CallbackQuery, ctx: AppCtx, state: FSMContext) -> None:
    await c.answer()
    await state.set_state(None)
    o = ctx.db.order(int(c.data[4:]))
    if o:
        await c.message.answer(T.order_card(ctx.data, o), reply_markup=K.order(ctx.data, o))


@router.callback_query(F.data.startswith("st:"))
async def stage_start(c: CallbackQuery, ctx: AppCtx, state: FSMContext) -> None:
    await c.answer()
    o = ctx.db.order(int(c.data[3:]))
    if not o or o["done"] >= STAGES:
        return
    await state.set_state(Master.upload)
    await state.update_data(no=o["no"])
    await c.message.answer(T.stage_ask(ctx.data, o), reply_markup=K.upload(o["no"], len(ctx.db.media(o["no"], o["done"]))))


@router.message(Master.upload, F.photo | F.video)
async def stage_media(m: Message, ctx: AppCtx, state: FSMContext) -> None:
    no = (await state.get_data())["no"]
    o = ctx.db.order(no)
    kind, fid = ("photo", m.photo[-1].file_id) if m.photo else ("video", m.video.file_id)
    n = ctx.db.add_media(no, o["done"], kind, fid)
    await m.answer(f"Принято: {n}", reply_markup=K.upload(no, n))


@router.callback_query(F.data.startswith("send:"))
async def stage_send(c: CallbackQuery, ctx: AppCtx, state: FSMContext, bot: Bot) -> None:
    no = int(c.data[5:])
    o = ctx.db.order(no)
    if not o or o["done"] >= STAGES or not ctx.db.media(no, o["done"]):
        await c.answer("Нет фото для этапа")
        return
    await c.answer()
    await state.set_state(None)
    stage = o["done"] + 1
    o = await close_stage(bot, ctx, no)
    note = "\n<i>Клиент получил фото</i>" if o["user_id"] else ""
    if o["done"] == STAGES:
        await c.message.answer(f"🎉 №{no} готов. Клиенту ушли памятка и просьба об отзыве.\n⏰ Напоминание через 3 месяца.{note}",
                               reply_markup=K.ready(no))
        return
    await c.message.answer(f"Этап {stage}/{STAGES} сохранён ✓{note}")
    await c.message.answer(T.order_card(ctx.data, o), reply_markup=K.order(ctx.data, o))


@router.callback_query(F.data.startswith("rem:"))
async def remind_now(c: CallbackQuery, ctx: AppCtx, bot: Bot) -> None:
    o = ctx.db.order(int(c.data[4:]))
    await c.answer()
    if o and o["user_id"]:
        await send_reminder(bot, ctx, o)
        await c.message.answer("Напоминание отправлено ✓")
