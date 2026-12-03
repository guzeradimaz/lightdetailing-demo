"""Сквозной сценарий через настоящий Dispatcher aiogram с подменённой сессией (без сети):
клиент считает цену Belgee X50 -> записывается -> мастер принимает авто -> 5 этапов с фото ->
клиент получает «Этап k/5», «готово», памятку и просьбу об отзыве; /demo_order и /demo_remind."""
import itertools
from datetime import date, datetime

import pytest
from aiogram import Bot
from aiogram.client.default import DefaultBotProperties
from aiogram.client.session.base import BaseSession
from aiogram.methods import AnswerCallbackQuery, SendMediaGroup, SendMessage, SendPhoto, SendVideo
from aiogram.types import CallbackQuery, Chat, Contact, Message, PhotoSize, Update, User

from ld_bot.handlers import client as client_h
from ld_bot.main import build
from tests.conftest import ADMIN

CLIENT = 555
_ids = itertools.count(1)


class FakeSession(BaseSession):
    def __init__(self):
        super().__init__()
        self.calls = []

    async def make_request(self, bot, method, timeout=None):
        self.calls.append(method)
        chat = Chat(id=getattr(method, "chat_id", 0) or 0, type="private")
        photo = [PhotoSize(file_id=f"tg{next(_ids)}", file_unique_id="u", width=1, height=1)]
        if isinstance(method, SendMediaGroup):
            return [Message(message_id=next(_ids), date=datetime.now(), chat=chat, photo=photo) for _ in method.media]
        if isinstance(method, (SendPhoto, SendVideo)):
            return Message(message_id=next(_ids), date=datetime.now(), chat=chat, photo=photo, caption=method.caption)
        if isinstance(method, SendMessage):
            return Message(message_id=next(_ids), date=datetime.now(), chat=chat, text=method.text)
        return True

    async def stream_content(self, *a, **kw):  # pragma: no cover
        yield b""

    async def close(self):
        pass

    def to(self, chat_id, kinds=(SendMessage, SendPhoto, SendVideo, SendMediaGroup)):
        return [c for c in self.calls if isinstance(c, kinds) and c.chat_id == chat_id]

    def texts(self, chat_id):
        out = []
        for c in self.to(chat_id):
            if isinstance(c, SendMessage):
                out.append(c.text)
            elif isinstance(c, SendMediaGroup):
                out.append(c.media[0].caption or "")
            else:
                out.append(c.caption or "")
        return out

    def buttons(self, chat_id):
        for c in reversed(self.to(chat_id, (SendMessage, SendPhoto))):
            rm = getattr(c, "reply_markup", None)
            if rm is not None and hasattr(rm, "inline_keyboard"):
                return {b.text: b.callback_data for row in rm.inline_keyboard for b in row}
        return {}


def user(uid):
    return User(id=uid, is_bot=False, first_name="Алексей" if uid == CLIENT else "Мастер")


def msg(uid, text=None, **kw):
    return Message(message_id=next(_ids), date=datetime.now(), chat=Chat(id=uid, type="private"), from_user=user(uid), text=text, **kw)


def cb(uid, data):
    return CallbackQuery(id=str(next(_ids)), from_user=user(uid), chat_instance="x", data=data, message=msg(uid, "кнопки"))


@pytest.fixture
def env(settings, monkeypatch):
    monkeypatch.setattr(client_h, "today", lambda: date(2026, 12, 4))  # пятница
    session = FakeSession()
    bot = Bot("42:TEST", session=session, default=DefaultBotProperties(parse_mode="HTML"))
    ctx, dp, _ = build(settings)

    class E:
        pass

    e = E()
    e.s, e.ctx, e.bot = session, ctx, bot

    async def feed(ev):
        upd = Update(update_id=next(_ids), **({"message": ev} if isinstance(ev, Message) else {"callback_query": ev}))
        await dp.feed_update(bot, upd)

    async def press(uid, label):
        data = session.buttons(uid).get(label)
        assert data, f"no button {label!r} in {list(session.buttons(uid))}"
        await feed(cb(uid, data))

    e.feed, e.press = feed, press
    return e


async def test_full_client_master_flow(env):
    s, ctx = env.s, env.ctx
    await env.feed(msg(CLIENT, "/start"))
    assert "Light Detailing" in s.texts(CLIENT)[-1]
    await env.press(CLIENT, "💰 Рассчитать цену")
    await env.feed(msg(CLIENT, "белджи х50"))
    assert "Belgee X50</b>: класс C" in s.texts(CLIENT)[-1]
    await env.press(CLIENT, "Зоны риска · от 1 200")
    assert "1 200-1 600 BYN" in s.texts(CLIENT)[-1] and "1-2 дня" in s.texts(CLIENT)[-1]
    await env.press(CLIENT, "📅 Записаться")
    assert "сб, 5.12" in s.buttons(CLIENT) and "вс, 6.12" not in s.buttons(CLIENT)
    await env.press(CLIENT, "сб, 5.12")
    await env.feed(msg(CLIENT, contact=Contact(phone_number="+375291234567", first_name="Алексей", user_id=CLIENT)))
    assert "Заявка №57" in s.texts(CLIENT)[-2] and "зоны риска" in s.texts(CLIENT)[-2]

    card = s.texts(ADMIN)[-1]
    assert "Заявка №57" in card and "1200-1600 BYN" in card and "сб, 5.12" in card
    await env.press(ADMIN, "✅ Принять авто")
    assert "принята в работу, заказ №214" in s.texts(CLIENT)[-1]

    for k in range(1, 6):
        label = next(b for b in s.buttons(ADMIN) if b.startswith(f"📸 Этап {k}/5"))
        await env.press(ADMIN, label)
        if k == 1:  # «Отмена» возвращает карточку заказа, этап можно начать заново
            await env.press(ADMIN, "Отмена")
            await env.press(ADMIN, label)
        assert "✅ Отправить клиенту" not in str(s.buttons(ADMIN))
        await env.feed(msg(ADMIN, photo=[PhotoSize(file_id=f"p{k}", file_unique_id="u", width=1, height=1)]))
        if k == 3:
            await env.feed(msg(ADMIN, photo=[PhotoSize(file_id="p3b", file_unique_id="u", width=1, height=1)]))
        await env.press(ADMIN, next(b for b in s.buttons(ADMIN) if b.startswith("✅ Отправить клиенту")))
        if k < 5:
            assert f"Этап {k}/5" in s.texts(CLIENT)[-1]
    album = [c for c in s.to(CLIENT, (SendMediaGroup,))]
    assert len(album) == 1 and len(album[0].media) == 2  # этап 3: два фото альбомом
    tail = s.texts(CLIENT)[-4:]
    assert "готова" in tail[0] and "Памятка" in tail[1] and "отзыв" in tail[2] and "3 месяца" in tail[3]
    assert {"⭐ Google", "⭐ Яндекс"} <= set(dict((b.text, b.url) for c in s.to(CLIENT, (SendMessage,)) if c.reply_markup and hasattr(c.reply_markup, "inline_keyboard") for r in c.reply_markup.inline_keyboard for b in r))
    o = ctx.db.order(214)
    assert o["done"] == 5 and o["remind_at"]

    # история и фото этапа доступны клиенту
    await env.feed(msg(CLIENT, "/cars"))
    assert "5/5" in s.texts(CLIENT)[-1]
    await env.press(CLIENT, "📷 3")
    assert "Этап 3/5" in s.texts(CLIENT)[-1]

    # напоминание вручную из карточки мастера
    await env.press(ADMIN, "🔔 Напомнить сейчас (демо)")
    assert "Прошло 3 месяца" in s.texts(CLIENT)[-1]


async def test_client_cannot_use_master_buttons(env):
    await env.feed(cb(CLIENT, "a:leads"))
    await env.feed(cb(CLIENT, "st:214"))
    assert env.s.texts(CLIENT) == []


async def test_demo_order_and_remind(env):
    s = env.s
    await env.feed(msg(CLIENT, "/demo_order"))
    caps = s.texts(CLIENT)
    assert sum(1 for t in caps if "/5" in t and "Этап" in t) == 5
    assert any("Памятка" in t for t in caps) and any("отзыв" in t for t in caps)
    no = env.ctx.db.orders_of(CLIENT)[0]["no"]
    assert all(m["kind"] == "photo" and m["file_id"].startswith("tg") for m in env.ctx.db.media(no, 2))  # file_id запомнились
    await env.feed(msg(CLIENT, "/demo_remind"))
    assert "Прошло 3 месяца" in s.texts(CLIENT)[-1]


async def test_demo_admin_and_site_lead_notification(env):
    await env.feed(msg(777, "/demo_admin"))
    assert "Режим мастера включён" in env.s.texts(777)[-1]
    from ld_bot.services import notify_admins
    lead = env.ctx.db.add_lead(source="site", kind="consult", name="Ира", phone="+375291112233", car="Audi A8")
    assert await notify_admins(env.bot, env.ctx, lead) == 2
    assert "с сайта" in env.s.texts(777)[-1] and "консультация" in env.s.texts(777)[-1]
    await env.feed(msg(777, "/demo_reset"))
    assert not env.ctx.is_admin(777)


async def test_free_text(env):
    await env.feed(msg(CLIENT, "привет"))
    assert "понимаю кнопки" in env.s.texts(CLIENT)[-1]
    await env.feed(msg(CLIENT, "zeekr"))
    assert "Нашёл 3" in env.s.texts(CLIENT)[-1]
