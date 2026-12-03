# Light Detailing: proposal, site and Telegram bot (demo)

Demo for the detailing studio Light Detailing (PPF wrapping, polishing, ceramic, interior cleaning), Minsk, Shchyotovka 35. Made without the business, to show the idea.

Live: https://guzerchuk.site/demo/lightdetailing/

| Path | What | URL |
| --- | --- | --- |
| `public/index.html` | Commercial proposal (RU): pains, offer, three live demos, price $490 | `/demo/lightdetailing/` |
| `public/tokens.css` | Palette: near-black graphite + cold "light" accent `#E6ECF5`, ice `#9DB4CF`; Unbounded + Manrope. Same values in `web/app/globals.css` | |
| `public/site/` | Static export of the Next.js site (built, do not edit) | `/demo/lightdetailing/site/` |
| `public/bot/index.html` | Web emulator of the bot: client and master views, "Сценарий" autoplay with stage photo reports | `/demo/lightdetailing/bot/` |
| `public/insta/` | Instagram DM emulator: generic `index.html`, brand data in `brand.js` | `/demo/lightdetailing/insta/` |
| `public/data/` | Copy of `web/data/*.json` for the emulator (built) | |
| `public/img/` | Wikimedia Commons placeholders, see `CREDITS.txt` | |
| `web/` | Site source: Next.js 14, Tailwind, TypeScript, `basePath: /demo/lightdetailing/site` | |
| `web/data/pricing.json` | **Single source**: body classes A-E × packages, extras, durations, ~80 models → class, worked examples | |
| `web/data/config.json` | Contacts, ratings, 5 work stages, care memo, reminder days | |
| `bot/` | Real bot: Python 3.11, aiogram 3, SQLite, site lead API, reminder scheduler. See `bot/README.md` | |
| `SHOWCASE.md` | 2-minute demo script and owner questions (RU) | |

## Run

```bash
cd web && npm i && npm run dev        # http://localhost:3000/demo/lightdetailing/site/
cd web && npm run export              # pricing check + build -> ../public/site, data -> ../public/data and ../bot/data
cd bot && python3.11 -m venv .venv && .venv/bin/pip install -r requirements-dev.txt
cd bot && .venv/bin/python -m pytest -q && .venv/bin/python -m ld_bot.main --check
./deploy.sh                           # static deploy to guzerchuk.site
```

Price formula lives in `web/lib/pricing.ts`, mirrored in `bot/ld_bot/pricing.py` and the emulator; `examples` in `pricing.json` are checked by both `web/scripts/check-pricing.ts` and pytest. The site posts leads to the relative `../api/lead` (bot HTTP API on 127.0.0.1:8812); without it the form falls back to success + Telegram/Viber links.

All prices are placeholders marked "примерно" until the owner sends real ones.

Author: Dmitry Guzerchuk, [guzerchuk.site](https://guzerchuk.site), [@guzerchuk](https://t.me/guzerchuk)
