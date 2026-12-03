# Light Detailing - Telegram-бот (демо)

Python 3.11 + aiogram 3 + SQLite. Один процесс: бот (long polling), HTTP API для заявок с сайта и планировщик напоминаний.

## Что умеет

- **Клиент**: цена по модели (поиск текстом: «белджи х50», «монжаро») или по размеру кузова, пакеты и срок,
  запись на работу или консультацию на свободный день, «Мои авто» с историей этапов и фото.
- **Мастер** (`ADMIN_IDS` или `/demo_admin`): заявки с сайта и из бота, «Принять авто», этапы
  приёмка → подготовка → оклейка → сборка → готово. Мастер присылает фото/видео, жмёт «Отправить клиенту» -
  клиент получает «Этап 2/5: подготовка кузова ✅» с медиа.
- **Финал**: «Машина готова», памятка по уходу (плёнка или керамика), кнопки отзыва Google/Яндекс,
  напоминание об осмотре через 3 месяца (планировщик).
- **Демо**: `/demo_order` - заказ на вас с тестовыми фото из `assets/`, все 5 этапов подряд;
  `/demo_remind` - напоминание сейчас; `/demo_reset` - сброс.

## Запуск

```bash
python3.11 -m venv .venv && .venv/bin/pip install -r requirements-dev.txt
cp .env.example .env            # BOT_TOKEN, ADMIN_IDS
.venv/bin/python -m ld_bot.main --check   # сухая проверка без токена
.venv/bin/python -m pytest -q
.venv/bin/python -m ld_bot.main
```

Docker: `docker compose up -d --build` (API на 127.0.0.1:8813).

## Данные

`data/pricing.json` и `data/config.json` - копия `web/data/` (единый источник для сайта, эмулятора и бота).
`cd ../web && npm run export` обновляет все копии, тест `test_bot_copy_equals_site_data` ловит расхождение.
Цены примерные, пример расчёта (`examples`) проверяют и pytest, и `web/scripts/check-pricing.ts`.

## Сайт → бот

Сайт шлёт заявку на относительный `../api/lead`. nginx:

```nginx
location /demo/lightdetailing/api/ { proxy_pass http://127.0.0.1:8813; proxy_set_header X-Real-IP $remote_addr; }
```

Без API сайт показывает успех и ссылки на Telegram/Viber студии.
