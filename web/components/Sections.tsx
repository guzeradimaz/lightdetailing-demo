import { config, img, pricing } from '@/lib/data';
import { money } from '@/lib/pricing';
import Compare from './Compare';
import {
  IconArrow,
  IconCamera,
  IconChat,
  IconClock,
  IconGift,
  IconInsta,
  IconPhone,
  IconPin,
  IconStar,
  IconTelegram,
  IconTruck,
  IconViber,
  IconWhatsapp,
} from './Icons';

const [google, yandex] = config.ratings;
const yandexWidget = `https://yandex.by/map-widget/v1/?text=${encodeURIComponent(config.fullAddress)}&z=16`;
// Ссылки на соседние демо: из /demo/lightdetailing/site -> /demo/lightdetailing/. Без basePath не показываем.
const PROPOSAL = (process.env.NEXT_PUBLIC_BASE_PATH ?? '').replace(/\/site$/, '/');

export function Header() {
  return (
    <header className="sticky top-0 z-40 border-b border-line bg-bg/95 backdrop-blur">
      <div className="wrap flex h-[60px] items-center justify-between gap-3">
        <a href="#top" className="font-head text-[15px] font-semibold uppercase tracking-[0.12em]">
          Light<span className="text-ice"> Detailing</span>
        </a>
        <nav className="hidden items-center gap-6 text-[14px] text-muted lg:flex">
          <a href="#calc" className="hover:text-ink">Цены</a>
          <a href="#report" className="hover:text-ink">Фотоотчёт</a>
          <a href="#works" className="hover:text-ink">Работы</a>
          <a href="#contacts" className="hover:text-ink">Контакты</a>
        </nav>
        <a href={config.phoneHref} className="btn-sm border border-line bg-surface text-[13px]">
          <IconPhone size={16} className="text-ice" />
          <span className="hidden sm:inline">{config.phone}</span>
          <span className="sm:hidden">Позвонить</span>
        </a>
      </div>
    </header>
  );
}

function Ratings() {
  return (
    <div className="flex flex-wrap gap-2">
      <a href={google.url} target="_blank" rel="noopener" className="inline-flex h-9 items-center gap-1.5 rounded-full border border-line bg-black/40 px-3 text-[13px] font-semibold">
        <IconStar size={14} className="fill-current text-accent" /> Google {Number(google.rating).toFixed(1).replace('.', ',')} · {google.reviews} отзыва
      </a>
      <a href={yandex.url} target="_blank" rel="noopener" className="inline-flex h-9 items-center gap-1.5 rounded-full border border-line bg-black/40 px-3 text-[13px] font-semibold">
        <IconStar size={14} className="text-accent" /> Яндекс · {yandex.reviews} отзывов
      </a>
    </div>
  );
}

export function Hero() {
  return (
    <section id="top" className="relative overflow-hidden border-b border-line">
      <img src={img('hero.jpg')} alt="" className="absolute inset-0 h-full w-full object-cover opacity-60" />
      <div className="absolute inset-0 bg-[linear-gradient(180deg,rgba(9,9,11,.35)_0%,rgba(9,9,11,.75)_55%,#09090B_100%)] md:bg-[linear-gradient(90deg,#09090B_0%,rgba(9,9,11,.85)_45%,rgba(9,9,11,.2)_100%)]" />
      <div className="wrap relative flex min-h-[540px] flex-col justify-end pb-8 pt-28 md:min-h-[600px] md:justify-center md:py-20">
        <Ratings />
        <h1 className="mt-4 max-w-[760px] font-head text-[29px] font-semibold leading-[1.12] tracking-[-0.03em] md:text-[50px]">
          Оклейка, полировка и керамика в Минске.{' '}
          <span className="text-ice">Фотоотчёт по каждому этапу</span>
        </h1>
        <p className="mt-3 flex items-center gap-2 text-[15px] text-ink2">
          <IconPin size={18} className="shrink-0 text-ice" /> {config.address}
        </p>
        <div className="mt-6 grid gap-2 sm:flex">
          <a href="#calc" className="btn-primary">
            Рассчитать цену <IconArrow size={18} />
          </a>
          <a href={config.telegramUrl} target="_blank" rel="noopener" className="btn-ghost bg-black/40">
            <IconTelegram size={20} className="text-ice" /> Написать в Telegram
          </a>
        </div>
      </div>
    </section>
  );
}

export function Report() {
  const photos = ['stage-1.jpg', 'stage-2.jpg', 'stage-3.jpg', 'stage-4.jpg', 'stage-5.jpg'];
  const n = config.stages.length;
  return (
    <section id="report" className="border-b border-line bg-[#0d0e11]">
      <div className="wrap py-10 md:py-16">
        <div className="eyebrow">Как мы работаем</div>
        <h2 className="h2 mt-2">Фотоотчёт на каждом этапе</h2>
        <p className="mt-2 text-[15px] text-ink2">Фото и видео приходят вам в Telegram. История сохраняется.</p>
        <ol className="-mx-4 mt-6 flex snap-x gap-3 overflow-x-auto px-4 pb-2 md:mx-0 md:grid md:grid-cols-5 md:overflow-visible md:px-0">
          {config.stages.map((s, i) => (
            <li key={s.id} className="card w-[230px] shrink-0 snap-start overflow-hidden md:w-auto">
              <div className="relative aspect-[4/3]">
                <img src={img(photos[i])} alt={s.name} className="h-full w-full object-cover" loading="lazy" />
                <span className="absolute left-2 top-2 rounded-md bg-black/70 px-2 py-1 text-[11px] font-bold">
                  {s.n}/{n}
                </span>
              </div>
              <div className="p-3">
                <b className="block text-[15px]">{s.name}</b>
                <span className="text-[13px] leading-snug text-muted">{s.text}</span>
              </div>
            </li>
          ))}
        </ol>
        <div className="mt-5 grid gap-3 md:grid-cols-[1fr_1.2fr] md:items-center">
          <div className="max-w-[360px] rounded-[18px] rounded-bl-[6px] border border-line bg-raised p-1.5">
            <img src={img('stage-2.jpg')} alt="Фото этапа в Telegram" className="aspect-[4/3] w-full rounded-[13px] object-cover" loading="lazy" />
            <div className="px-2.5 pb-1.5 pt-2 text-[14px] leading-snug">
              <b>Этап 2/5: подготовка кузова ✅</b>
              <br />
              <span className="text-ink2">Belgee X50 · мойка и обезжиривание</span>
            </div>
          </div>
          <div className="space-y-2 text-[14.5px] text-ink2">
            <p className="flex gap-2">
              <IconCamera size={20} className="shrink-0 text-ice" /> Мастер жмёт одну кнопку - вам приходит фото этапа.
            </p>
            <p className="flex gap-2">
              <IconChat size={20} className="shrink-0 text-ice" /> Объясняем, что и зачем делаем.
            </p>
            {PROPOSAL.length > 1 && (
              <a href={`${PROPOSAL}bot/`} target="_top" className="inline-flex h-10 items-center gap-1.5 font-semibold text-accent">
                Посмотреть в демо-боте <IconArrow size={16} />
              </a>
            )}
          </div>
        </div>
      </div>
    </section>
  );
}

export function Works() {
  const c = (id: string) => money(pricing.packages.find((p) => p.id === id)!.prices.C[0]);
  const items = [
    { src: 'stage-3.jpg', t: 'Зоны риска', s: `кроссовер от ${c('risk')} BYN` },
    { src: 'stage-3b.jpg', t: 'Полная оклейка', s: `кроссовер от ${c('full')} BYN` },
    { src: 'stage-4.jpg', t: 'Полировка + керамика', s: `кроссовер от ${c('polish')} BYN` },
    { src: 'dryclean.jpg', t: 'Химчистка салона', s: `кроссовер от ${c('dryclean')} BYN` },
  ];
  return (
    <section id="works" className="border-b border-line">
      <div className="wrap py-10 md:py-16">
        <div className="flex items-end justify-between gap-3">
          <div>
            <div className="eyebrow">Работы</div>
            <h2 className="h2 mt-2">До и после</h2>
          </div>
          <span className="demo-tag mb-1">фото-заглушки</span>
        </div>
        <div className="mt-6 grid gap-3 md:grid-cols-[1.2fr_1fr]">
          <div>
            <Compare before={img('stage-1.jpg')} after={img('stage-5.jpg')} alt="Belgee X50" />
            <p className="mt-2 text-[13px] text-muted">Belgee X50 · тяните ползунок</p>
          </div>
          <div className="grid grid-cols-2 gap-3">
            {items.map((w) => (
              <a key={w.t} href="#calc" className="card overflow-hidden hover:border-[#3a3d44]">
                <img src={img(w.src)} alt={w.t} className="aspect-square w-full object-cover" loading="lazy" />
                <div className="p-2.5">
                  <b className="block text-[14px] leading-tight">{w.t}</b>
                  <span className="text-[12px] text-muted">{w.s}</span>
                </div>
              </a>
            ))}
          </div>
        </div>
      </div>
    </section>
  );
}

export function Perks() {
  const items = [
    { icon: <IconCamera size={22} />, t: 'Фото и видео этапов', s: 'Видно, что с машиной' },
    { icon: <IconChat size={22} />, t: 'Объясняем', s: 'Что и зачем делаем' },
    { icon: <IconTruck size={22} />, t: 'Доставка машины', s: 'Организуем сами' },
    { icon: <IconGift size={22} />, t: 'Бонусы', s: 'На крупные заказы' },
  ];
  return (
    <section className="border-b border-line bg-[#0d0e11]">
      <div className="wrap py-10 md:py-14">
        <div className="eyebrow">Из отзывов клиентов</div>
        <div className="mt-4 grid grid-cols-2 gap-2.5 md:grid-cols-4 md:gap-4">
          {items.map((i) => (
            <div key={i.t} className="card p-3.5 md:p-5">
              <span className="grid h-10 w-10 place-items-center rounded-[12px] bg-accent text-accent-ink">{i.icon}</span>
              <div className="mt-3 text-[15px] font-bold leading-tight">{i.t}</div>
              <div className="mt-1 text-[13px] text-muted">{i.s}</div>
            </div>
          ))}
        </div>
      </div>
    </section>
  );
}

export function Contacts() {
  return (
    <section id="contacts">
      <div className="wrap grid gap-4 py-10 md:grid-cols-[1fr_1.3fr] md:py-16">
        <div>
          <div className="eyebrow">Контакты</div>
          <h2 className="h2 mt-2">{config.address}</h2>
          <dl className="mt-4 space-y-2.5 text-[15px]">
            <div className="flex gap-3">
              <IconPin size={20} className="mt-0.5 shrink-0 text-ice" />
              <dt>{config.fullAddress}</dt>
            </div>
            <div className="flex gap-3">
              <IconClock size={20} className="mt-0.5 shrink-0 text-ice" />
              <dt className="text-ink2">Часы работы уточняются</dt>
            </div>
          </dl>
          <div className="mt-5 grid gap-2">
            <a href={config.phoneHref} className="btn-primary w-full">
              <IconPhone size={18} /> {config.phone}
            </a>
            <div className="grid grid-cols-2 gap-2">
              <a href={config.telegramUrl} target="_blank" rel="noopener" className="btn-ghost">
                <IconTelegram size={20} className="text-ice" /> Telegram
              </a>
              <a href={config.viber} className="btn-ghost">
                <IconViber size={20} className="text-ice" /> Viber
              </a>
              <a href={config.whatsapp} target="_blank" rel="noopener" className="btn-ghost">
                <IconWhatsapp size={20} className="text-ice" /> WhatsApp
              </a>
              <a href={config.instagramUrl} target="_blank" rel="noopener" className="btn-ghost">
                <IconInsta size={20} className="text-ice" /> Instagram
              </a>
            </div>
          </div>
        </div>
        <div className="card overflow-hidden">
          <iframe
            title={`${config.brand} на карте`}
            src={yandexWidget}
            className="block h-[320px] w-full md:h-full md:min-h-[400px]"
            loading="lazy"
          />
        </div>
      </div>
    </section>
  );
}

export function Footer() {
  return (
    <footer className="border-t border-line bg-[#0d0e11]">
      <div className="wrap space-y-1 py-8 text-[13px] text-muted">
        <p>
          <b className="text-ink">{config.brand}</b> · {config.fullAddress} · {config.phone}
        </p>
        <p>
          Демо-концепт, не официальный сайт, цены примерные ·{' '}
          <a href="https://guzerchuk.site" className="text-ink underline underline-offset-2">
            Дмитрий Гузерчук · guzerchuk.site
          </a>{' '}
          ·{' '}
          <a href={img('CREDITS.txt')} className="underline underline-offset-2">
            фото
          </a>
        </p>
      </div>
    </footer>
  );
}

export function DemoBar() {
  return (
    <div className="fixed inset-x-0 bottom-0 z-40 flex h-[var(--bar-h)] items-center justify-center gap-2 border-t border-line bg-accent px-3 text-[12px] font-semibold text-accent-ink">
      <span className="shrink-0 whitespace-nowrap rounded bg-accent-ink px-1.5 py-0.5 text-[10px] uppercase tracking-wider text-accent">Демо-версия</span>
      <span className="min-w-0 truncate">демо-концепт, не официальный сайт</span>
      {PROPOSAL.length > 1 && (
        <a href={PROPOSAL} target="_top" className="shrink-0 underline underline-offset-2">
          к предложению
        </a>
      )}
    </div>
  );
}
