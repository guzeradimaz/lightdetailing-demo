'use client';

import { useMemo, useState } from 'react';
import { pricing } from '@/lib/data';
import { daysLabel, estimate, money, rangeLabel, searchModels, togglePackage, type Model } from '@/lib/pricing';
import { useLead } from './Lead';
import { IconArrow, IconCheck, IconSearch } from './Icons';

const popular = pricing.popular.map((id) => pricing.models.find((m) => m.id === id)!).filter(Boolean);

function ModelInput({ onPick }: { onPick: (m: Model) => void }) {
  const [q, setQ] = useState('');
  const [focus, setFocus] = useState(false);
  const list = useMemo(() => searchModels(pricing, q, 7), [q]);
  return (
    <div>
      <div className="relative">
        <span className="pointer-events-none absolute left-4 top-1/2 -translate-y-1/2 text-muted">
          <IconSearch size={20} />
        </span>
        <input
          className="input pl-11"
          placeholder="Марка и модель: belgee x50, монжаро, a8"
          value={q}
          onChange={(e) => setQ(e.target.value)}
          onFocus={() => setFocus(true)}
          onBlur={() => setTimeout(() => setFocus(false), 150)}
          autoComplete="off"
          aria-label="Марка и модель"
        />
        {focus && q && (
          <ul className="absolute inset-x-0 top-[calc(100%+6px)] z-20 overflow-hidden rounded-[14px] border border-line bg-raised" role="listbox">
            {list.map((m) => (
              <li key={m.id}>
                <button
                  className="flex w-full items-center justify-between gap-3 px-4 py-3 text-left hover:bg-surface"
                  onMouseDown={(e) => e.preventDefault()}
                  onClick={() => onPick(m)}
                >
                  <span>
                    <span className="text-muted">{m.brand}</span> <b>{m.name}</b>
                  </span>
                  <span className="text-[12px] text-muted">класс {m.class}</span>
                </button>
              </li>
            ))}
            {!list.length && <li className="px-4 py-3 text-sm text-muted">Нет в списке - выберите размер кузова ниже</li>}
          </ul>
        )}
      </div>
      <div className="mt-2.5 flex flex-wrap gap-2">
        {popular.map((m) => (
          <button key={m.id} className="chip" onClick={() => onPick(m)}>
            {m.brand} {m.name}
          </button>
        ))}
      </div>
    </div>
  );
}

export default function Calculator() {
  const openLead = useLead();
  const [model, setModel] = useState<Model | null>(null);
  const [cls, setCls] = useState<string | null>(null);
  const [pkgs, setPkgs] = useState<string[]>([]);
  const [extras, setExtras] = useState<string[]>([]);
  const est = cls ? estimate(pricing, cls, pkgs, extras) : null;
  const clsInfo = pricing.classes.find((c) => c.id === cls);
  const carName = model ? `${model.brand} ${model.name}` : clsInfo ? `Класс ${clsInfo.id}: ${clsInfo.name.toLowerCase()}` : '';

  function pick(m: Model) {
    setModel(m);
    setCls(m.class);
  }

  function book() {
    if (!est || !cls) return;
    const names = pricing.packages.filter((p) => pkgs.includes(p.id)).map((p) => p.name);
    const ex = pricing.extras.filter((x) => extras.includes(x.id)).map((x) => x.name.toLowerCase());
    openLead({
      title: `${carName} · ${[...names, ...ex].join(', ')}`,
      summary: `${rangeLabel(est.price)} · ${daysLabel(est.days)}`,
      payload: {
        kind: 'work',
        model: model?.id ?? `class-${cls}`,
        packages: pkgs,
        extras,
        estimate: `${est.price[0]}-${est.price[1]} BYN, ${daysLabel(est.days)}`,
      },
    });
  }

  return (
    <section id="calc" className="border-b border-line">
      <div className="wrap py-10 md:py-16">
        <div className="eyebrow">Калькулятор</div>
        <h2 className="h2 mt-2">Цена за 10 секунд</h2>
        <p className="mt-2 text-[15px] text-ink2">Машина и пакет - сразу вилка цены и срок.</p>

        <div className="mt-6 grid gap-4 md:grid-cols-[1.4fr_1fr] md:items-start">
          <div className="space-y-4">
            <div className="card p-4 md:p-5">
              <div className="mb-3 flex items-center gap-2 text-[14px] font-bold">
                <span className="grid h-6 w-6 place-items-center rounded-full bg-accent text-[12px] text-accent-ink">1</span> Машина
              </div>
              {model ? (
                <div className="flex items-center justify-between gap-3 rounded-[14px] border border-accent/60 bg-bg px-4 py-3">
                  <div>
                    <div className="text-[12px] text-muted">{model.brand}</div>
                    <div className="text-[18px] font-bold">{model.name}</div>
                  </div>
                  <button className="btn-sm border border-line bg-surface" onClick={() => setModel(null)}>
                    Изменить
                  </button>
                </div>
              ) : (
                <ModelInput onPick={pick} />
              )}
              <div className="mt-3">
                <div className="mb-1.5 text-[12px] text-muted">{model ? 'Класс кузова определён сам' : 'Или размер кузова'}</div>
                <div className="grid grid-cols-5 gap-1.5">
                  {pricing.classes.map((c) => (
                    <button
                      key={c.id}
                      title={c.hint}
                      className={`h-12 rounded-[11px] border text-center leading-tight ${cls === c.id ? 'border-accent bg-accent text-accent-ink' : 'border-line bg-bg text-ink2'}`}
                      onClick={() => setCls(c.id)}
                    >
                      <b className="block text-[15px]">{c.id}</b>
                      <span className="block text-[10px] opacity-80">{c.name}</span>
                    </button>
                  ))}
                </div>
              </div>
            </div>

            <div className="card p-4 md:p-5">
              <div className="mb-3 flex items-center gap-2 text-[14px] font-bold">
                <span className="grid h-6 w-6 place-items-center rounded-full bg-accent text-[12px] text-accent-ink">2</span> Что делаем
              </div>
              <div className="grid gap-2 sm:grid-cols-2">
                {pricing.packages.map((p) => {
                  const on = pkgs.includes(p.id);
                  const r = p.prices[cls ?? 'A'];
                  return (
                    <button
                      key={p.id}
                      onClick={() => setPkgs(togglePackage(pricing, pkgs, p.id))}
                      className={`flex items-start gap-3 rounded-[14px] border p-3 text-left transition-colors ${on ? 'border-accent bg-[#1c1f25]' : 'border-line bg-bg hover:border-[#3a3d44]'}`}
                      aria-pressed={on}
                    >
                      <span className={`mt-0.5 grid h-5 w-5 shrink-0 place-items-center rounded-md border ${on ? 'border-accent bg-accent text-accent-ink' : 'border-[#4a4f56]'}`}>
                        {on && <IconCheck size={14} strokeWidth={2.6} />}
                      </span>
                      <span className="min-w-0">
                        <b className="block text-[15px]">{p.name}</b>
                        <span className="block text-[12.5px] leading-snug text-muted">{p.what}</span>
                        <span className="mt-1 block text-[13px] font-semibold text-ice">
                          от {money(r[0])} BYN · {daysLabel(p.days)}
                        </span>
                      </span>
                    </button>
                  );
                })}
              </div>
              <div className="mb-2 mt-4 text-[13px] text-muted">Дополнительно</div>
              <div className="flex flex-wrap gap-2">
                {pricing.extras.map((x) => {
                  const on = extras.includes(x.id);
                  return (
                    <button
                      key={x.id}
                      className={on ? 'chip-on' : 'chip'}
                      onClick={() => setExtras(on ? extras.filter((y) => y !== x.id) : [...extras, x.id])}
                      aria-pressed={on}
                    >
                      {x.name} <span className="font-normal opacity-70">+{x.price[0]}</span>
                    </button>
                  );
                })}
              </div>
            </div>
          </div>

          <div className="card p-4 md:sticky md:top-[76px] md:p-5" aria-live="polite">
            <div className="flex items-center justify-between">
              <div className="eyebrow">Примерно</div>
              <span className="demo-tag">демо-цены</span>
            </div>
            {est ? (
              <>
                <div className="mt-2 text-[14px] text-ink2">{carName}</div>
                <div className="mt-1 font-head text-[30px] font-semibold leading-tight tracking-[-0.02em]">
                  {money(est.price[0])}-{money(est.price[1])} <span className="text-[18px] text-ink2">BYN</span>
                </div>
                <div className="mt-1 text-[14px] text-ink2">Срок: {daysLabel(est.days)}</div>
                <ul className="mt-3 divide-y divide-line border-y border-line text-[13.5px]">
                  {est.lines.map((l) => (
                    <li key={l.name} className="flex justify-between gap-3 py-2">
                      <span className="text-ink2">{l.name}</span>
                      <span className="whitespace-nowrap font-semibold">
                        {money(l.price[0])}-{money(l.price[1])}
                      </span>
                    </li>
                  ))}
                </ul>
                <button className="btn-primary mt-4 w-full" onClick={book}>
                  Записаться <IconArrow size={18} />
                </button>
                <p className="mt-2 text-[12px] text-muted">{pricing.note}</p>
              </>
            ) : (
              <p className="mt-3 text-[14px] leading-relaxed text-ink2">
                {cls ? 'Выберите пакет - цена появится здесь.' : 'Выберите машину и пакет - цена появится здесь.'}
              </p>
            )}
          </div>
        </div>
      </div>
    </section>
  );
}
