"""Демо-команды (DEMO_MODE=1): /demo_admin, /demo_reset, /demo_order, /demo_remind."""
from __future__ import annotations

import asyncio

from aiogram import Bot, F, Router
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.types import CallbackQuery, Message, ReplyKeyboardRemove

from .. import keyboards as K
from .. import texts as T
from ..context import AppCtx
from ..db import STAGES
from ..services import DEMO_ASSETS, close_stage, reminder_pass

router = Router(name="demo")


@router.message(Command("demo_admin"))
async def demo_admin(m: Message, ctx: AppCtx) -> None:
    if not ctx.settings.demo_mode:
        return
    on = not ctx.db.is_demo_admin(m.from_user.id)
    ctx.db.set_demo_admin(m.from_user.id, on)
    if on:
        await m.answer("🛠 Режим мастера включён. Заявки будут приходить вам.\n/admin - панель, /demo_admin - выключить.",
                       reply_markup=K.master_panel())
    else:
        await m.answer("Режим мастера выключен.", reply_markup=K.main_menu())


@router.message(Command("demo_reset"))
async def demo_reset(m: Message, ctx: AppCtx, state: FSMContext) -> None:
    if not ctx.settings.demo_mode:
        return
    ctx.db.reset_user(m.from_user.id)
    await state.clear()
    await m.answer("Данные демо сброшены.", reply_markup=ReplyKeyboardRemove())
    await m.answer(T.greet(ctx.data), reply_markup=K.main_menu())


async def run_demo_order(bot: Bot, ctx: AppCtx, uid: int) -> dict:
    """Заказ на вас как клиента: Belgee X50, зоны риска, 5 этапов с тестовыми фото из bot/assets."""
    o = ctx.db.add_order("Belgee X50", uid, film=True)
    await bot.send_message(uid, f"🧪 Демо-заказ №{o['no']}: Belgee X50, зоны риска.\nЭтапы придут сюда один за другим.")
    await bot.send_message(uid, T.accepted(o))
    for stage, files in enumerate(DEMO_ASSETS):
        for f in files:
            ctx.db.add_media(o["no"], stage, "asset", f)
        await asyncio.sleep(ctx.settings.demo_stage_delay)
        o = await close_stage(bot, ctx, o["no"])
    return o


@router.message(Command("demo_order"))
async def demo_order(m: Message, ctx: AppCtx, bot: Bot) -> None:
    if ctx.settings.demo_mode:
        await run_demo_order(bot, ctx, m.from_user.id)


@router.callback_query(F.data == "a:demo")
async def demo_order_cb(c: CallbackQuery, ctx: AppCtx, bot: Bot) -> None:
    await c.answer()
    if ctx.settings.demo_mode:
        await run_demo_order(bot, ctx, c.from_user.id)


@router.message(Command("demo_remind"))
async def demo_remind(m: Message, ctx: AppCtx, bot: Bot) -> None:
    if not ctx.settings.demo_mode:
        return
    if not ctx.db.force_reminders(m.from_user.id):
        await m.answer(f"Нет готовых заказов. Сначала /demo_order (этапов: {STAGES}).")
        return
    await reminder_pass(bot, ctx)
