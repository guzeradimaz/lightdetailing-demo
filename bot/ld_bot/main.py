"""Точка входа: Telegram-бот (long polling) + HTTP API для сайта + планировщик напоминаний.

    python -m ld_bot.main            # обычный запуск
    python -m ld_bot.main --check    # сухая проверка без токена и без сети Telegram
"""
from __future__ import annotations

import argparse
import asyncio
import json
import logging
import sys
import tempfile
from pathlib import Path

from aiohttp import ClientSession, web
from aiogram import Bot, Dispatcher
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode
from aiogram.fsm.storage.memory import MemoryStorage
from aiogram.types import BotCommand

from .api import create_app
from .config import Settings, load_settings
from .context import AppCtx
from .data import load_data
from .db import DB
from .handlers import client, demo, master
from .services import DEMO_ASSETS, notify_admins, reminder_pass

log = logging.getLogger("lightdetailing")


def build(settings: Settings, db_path: Path | str | None = None) -> tuple[AppCtx, Dispatcher, web.Application]:
    data = load_data(settings.data_dir)
    ctx = AppCtx(settings=settings, data=data, db=DB(db_path or settings.db_path))
    dp = Dispatcher(storage=MemoryStorage())
    dp["ctx"] = ctx
    for r in (demo.router, master.router, client.router):
        r._parent_router = None  # модульные роутеры можно подключать к новому диспетчеру (тесты, --check)
    dp.include_routers(demo.router, master.router, client.router)

    async def notify(lead: dict) -> None:
        await notify_admins(ctx.extra.get("bot"), ctx, lead)

    return ctx, dp, create_app(settings, data, ctx.db, notify)


async def start_http(app: web.Application, host: str, port: int) -> web.AppRunner:
    runner = web.AppRunner(app, access_log=None)
    await runner.setup()
    await web.TCPSite(runner, host, port).start()
    return runner


async def reminders_loop(bot: Bot, ctx: AppCtx) -> None:
    while True:
        try:
            n = await reminder_pass(bot, ctx)
            if n:
                log.info("reminders sent: %s", n)
        except Exception:  # noqa: BLE001
            log.exception("reminders")
        await asyncio.sleep(ctx.settings.reminder_check_sec)


async def run(settings: Settings) -> None:
    ctx, dp, app = build(settings)
    runner = await start_http(app, settings.http_host, settings.http_port)
    log.info("HTTP API: http://%s:%s%s/", settings.http_host, settings.http_port, settings.api_prefix)
    if not settings.bot_token:
        log.warning("BOT_TOKEN не задан: работает только HTTP API, заявки копятся в базе")
        try:
            await asyncio.Event().wait()
        finally:
            await runner.cleanup()
        return
    bot = Bot(settings.bot_token, default=DefaultBotProperties(parse_mode=ParseMode.HTML, link_preview_is_disabled=True))
    ctx.extra["bot"] = bot
    await bot.set_my_commands([
        BotCommand(command="start", description="Меню"),
        BotCommand(command="price", description="Цена по модели"),
        BotCommand(command="book", description="Записаться"),
        BotCommand(command="cars", description="Мои авто в работе"),
        BotCommand(command="demo_order", description="Демо: заказ с фотоотчётом"),
        BotCommand(command="demo_admin", description="Демо: режим мастера вкл/выкл"),
    ])
    task = asyncio.create_task(reminders_loop(bot, ctx))
    try:
        await dp.start_polling(bot, allowed_updates=dp.resolve_used_update_types())
    finally:
        task.cancel()
        await runner.cleanup()
        await bot.session.close()


async def dry_check(settings: Settings) -> int:
    tmp = Path(tempfile.mkdtemp()) / "check.db"
    ctx, dp, app = build(settings, tmp)
    p = ctx.data.pricing
    print(f"data: {len(p.models)} models, {len(p.packages)} packages, {len(p.extras)} extras ({settings.data_dir})")
    print(f"routers: {[r.name for r in dp.sub_routers]}, handlers: {sum(len(r.message.handlers) + len(r.callback_query.handlers) for r in dp.sub_routers)}")
    missing = [f for files in DEMO_ASSETS for f in files if not (settings.assets_dir / f).exists()]
    print("assets:", "ok" if not missing else f"missing {missing}")
    ok = not missing
    for ex in p.examples:
        est = p.estimate(p.model(ex["model"])["class"], ex["packages"], ex["extras"])
        ok &= list(est.price) == ex["price"] and list(est.days) == ex["days"]
    print("pricing examples:", "ok" if ok else "FAILED")
    port = 18812
    runner = await start_http(app, "127.0.0.1", port)
    base = f"http://127.0.0.1:{port}{settings.api_prefix}"
    async with ClientSession() as s:
        async with s.get(f"{base}/health") as r:
            print("GET health:", r.status)
            ok &= r.status == 200
        lead = {"kind": "work", "name": "Проверка", "phone": "+375 29 000-00-00", "model": "belgee-x50", "packages": ["risk"]}
        async with s.post(f"{base}/lead", json=lead) as r:
            print("POST lead:", r.status, json.dumps(await r.json()))
            ok &= r.status == 200
    await runner.cleanup()
    print("DRY CHECK", "OK" if ok else "FAILED")
    return 0 if ok else 1


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true", help="сухая проверка без токена")
    args = ap.parse_args()
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s: %(message)s")
    settings = load_settings()
    if args.check:
        sys.exit(asyncio.run(dry_check(settings)))
    asyncio.run(run(settings))


if __name__ == "__main__":
    main()
