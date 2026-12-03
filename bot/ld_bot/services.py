"""Действия, общие для хендлеров, демо-команд, HTTP API и планировщика."""
from __future__ import annotations

import logging
from datetime import datetime

from aiogram import Bot
from aiogram.types import FSInputFile, InputMediaPhoto, InputMediaVideo, Message

from . import keyboards as K
from . import texts as T
from .context import AppCtx
from .db import STAGES

log = logging.getLogger(__name__)

# демо-фото для /demo_order (bot/assets, те же заглушки, что на сайте)
DEMO_ASSETS = [["stage-1.jpg"], ["stage-2.jpg"], ["stage-3.jpg", "stage-3b.jpg"], ["stage-4.jpg"], ["stage-5.jpg"]]


def _input(ctx: AppCtx, kind: str, ref: str):
    if kind == "asset":
        return FSInputFile(ctx.settings.assets_dir / ref)
    return ref


async def send_media(bot: Bot, ctx: AppCtx, chat_id: int, items: list[dict], caption: str) -> list[Message]:
    """items: [{kind: photo|video|asset, file_id}]. Одно фото - с подписью, несколько - альбомом."""
    if not items:
        return [await bot.send_message(chat_id, caption)]
    if len(items) == 1:
        it = items[0]
        send = bot.send_video if it["kind"] == "video" else bot.send_photo
        return [await send(chat_id, _input(ctx, it["kind"], it["file_id"]), caption=caption)]
    media = [
        (InputMediaVideo if it["kind"] == "video" else InputMediaPhoto)(
            media=_input(ctx, it["kind"], it["file_id"]), caption=caption if i == 0 else None)
        for i, it in enumerate(items[:10])
    ]
    return list(await bot.send_media_group(chat_id, media))


async def notify_admins(bot: Bot | None, ctx: AppCtx, lead: dict) -> int:
    if not bot:
        return 0
    sent = 0
    for aid in ctx.admin_chat_ids():
        try:
            await bot.send_message(aid, T.lead_card(ctx.data, lead), reply_markup=K.lead(lead))
            sent += 1
        except Exception as e:  # noqa: BLE001 - мастер мог заблокировать бота
            log.warning("lead %s -> %s: %s", lead["id"], aid, e)
    return sent


async def close_stage(bot: Bot, ctx: AppCtx, no: int, now: datetime | None = None) -> dict:
    """Отправить клиенту медиа текущего этапа, закрыть этап, после 5-го - памятка, отзыв, напоминание."""
    o = ctx.db.order(no)
    stage = o["done"]
    if stage >= STAGES:
        return o
    if o["user_id"]:
        msgs = await send_media(bot, ctx, o["user_id"], ctx.db.media(no, stage), T.stage_caption(ctx.data, o, stage))
        _remember_file_ids(ctx, no, stage, msgs)
    o = ctx.db.advance(no, ctx.data.cfg["reminderDays"], now)
    if o["done"] == STAGES and o["user_id"]:
        await finish(bot, ctx, o)
    return o


def _remember_file_ids(ctx: AppCtx, no: int, stage: int, msgs: list[Message]) -> None:
    """Демо-фото с диска после первой отправки получают file_id - дальше шлём по нему."""
    items = ctx.db.media(no, stage)
    if not all(i["kind"] == "asset" for i in items) or len(msgs) != len(items):
        return
    ids = [m.photo[-1].file_id if m.photo else None for m in msgs]
    if all(ids):
        ctx.db.c.execute("DELETE FROM stage_media WHERE order_no=? AND stage=?", (no, stage))
        ctx.db.c.commit()
        for fid in ids:
            ctx.db.add_media(no, stage, "photo", fid)


async def finish(bot: Bot, ctx: AppCtx, o: dict) -> None:
    uid = o["user_id"]
    await bot.send_message(uid, T.care(ctx.data, bool(o["film"])))
    await bot.send_message(uid, T.review(), reply_markup=K.review(ctx.data))
    await bot.send_message(uid, T.reminder_planned(ctx.data))


async def send_reminder(bot: Bot, ctx: AppCtx, o: dict) -> None:
    await bot.send_message(o["user_id"], T.reminder(o), reply_markup=K.kb([K.B(text="📅 Записаться", callback_data="m:book")]))
    ctx.db.mark_reminded(o["no"])


async def reminder_pass(bot: Bot, ctx: AppCtx, now: datetime | None = None) -> int:
    n = 0
    for o in ctx.db.due_reminders(now):
        try:
            await send_reminder(bot, ctx, o)
            n += 1
        except Exception as e:  # noqa: BLE001
            log.warning("reminder %s: %s", o["no"], e)
            ctx.db.mark_reminded(o["no"])
    return n
