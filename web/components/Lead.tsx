'use client';

import { createContext, useCallback, useContext, useEffect, useMemo, useState, type ReactNode } from 'react';
import { sendLead, type LeadPayload } from '@/lib/api';
import { config } from '@/lib/data';
import { IconCheck, IconClose, IconTelegram, IconViber } from './Icons';

export type LeadDraft = {
  title: string; // «Belgee X50 · Зоны риска»
  summary: string; // «1 200-1 600 BYN · 1-2 дня»
  payload: Omit<LeadPayload, 'name' | 'phone' | 'day' | 'comment'>;
};

const Ctx = createContext<(d: LeadDraft) => void>(() => {});
export const useLead = () => useContext(Ctx);

export function LeadProvider({ children }: { children: ReactNode }) {
  const [draft, setDraft] = useState<LeadDraft | null>(null);
  const open = useCallback((d: LeadDraft) => setDraft(d), []);
  return (
    <Ctx.Provider value={open}>
      {children}
      {draft && <LeadSheet key={draft.title} draft={draft} onClose={() => setDraft(null)} />}
    </Ctx.Provider>
  );
}

const DOW = ['вс', 'пн', 'вт', 'ср', 'чт', 'пт', 'сб'];
function nextDays(n: number) {
  const out: { id: string; label: string }[] = [];
  const d = new Date();
  for (let i = 1; out.length < n; i++) {
    const x = new Date(d.getFullYear(), d.getMonth(), d.getDate() + i);
    const label = `${i === 1 ? 'завтра' : DOW[x.getDay()]}, ${x.getDate()}.${String(x.getMonth() + 1).padStart(2, '0')}`;
    out.push({ id: x.toISOString().slice(0, 10), label });
  }
  return out;
}
const digits = (s: string) => s.replace(/\D/g, '');

function LeadSheet({ draft, onClose }: { draft: LeadDraft; onClose: () => void }) {
  const days = useMemo(() => nextDays(5), []);
  const [name, setName] = useState('');
  const [phone, setPhone] = useState('+375 ');
  const [day, setDay] = useState(days[0].id);
  const [comment, setComment] = useState('');
  const [hp, setHp] = useState('');
  const [state, setState] = useState<'form' | 'sending' | 'done'>('form');
  const [err, setErr] = useState('');

  useEffect(() => {
    const prev = document.body.style.overflow;
    document.body.style.overflow = 'hidden';
    const onKey = (e: KeyboardEvent) => e.key === 'Escape' && onClose();
    window.addEventListener('keydown', onKey);
    return () => {
      document.body.style.overflow = prev;
      window.removeEventListener('keydown', onKey);
    };
  }, [onClose]);

  async function submit(e: React.FormEvent) {
    e.preventDefault();
    const d = digits(phone);
    if (name.trim().length < 2) return setErr('Как к вам обращаться?');
    if (d.length < 9 || d.length > 15) return setErr('Проверьте номер телефона');
    setErr('');
    setState('sending');
    await sendLead({ ...draft.payload, name: name.trim(), phone: phone.trim(), day, comment: comment.trim(), website: hp });
    setState('done');
  }

  return (
    <div className="fixed inset-0 z-50 flex items-end justify-center bg-black/75 md:items-center" onClick={onClose}>
      <div
        role="dialog"
        aria-modal="true"
        aria-label="Запись"
        className="max-h-[92dvh] w-full overflow-y-auto rounded-t-[22px] border border-line bg-surface p-4 pb-6 md:max-w-[440px] md:rounded-[22px] md:p-6"
        onClick={(e) => e.stopPropagation()}
      >
        <div className="mb-3 flex items-start justify-between gap-3">
          <div>
            <div className="eyebrow">{state === 'done' ? 'Готово' : 'Запись в студию'}</div>
            <div className="mt-1 text-[18px] font-bold leading-tight">{draft.title}</div>
            <div className="mt-1 text-[13px] font-semibold text-ice">{draft.summary}</div>
          </div>
          <button className="btn-sm border border-line bg-bg text-muted" onClick={onClose} aria-label="Закрыть">
            <IconClose size={18} />
          </button>
        </div>

        {state !== 'done' ? (
          <form onSubmit={submit} className="space-y-2.5" noValidate>
            <input className="input" placeholder="Имя" autoComplete="given-name" value={name} onChange={(e) => setName(e.target.value)} maxLength={60} />
            <input
              className="input"
              placeholder="+375 __ ___-__-__"
              inputMode="tel"
              autoComplete="tel"
              value={phone}
              onChange={(e) => setPhone(e.target.value)}
              maxLength={20}
            />
            <div>
              <div className="mb-1.5 text-[13px] text-muted">Удобный день</div>
              <div className="flex gap-2 overflow-x-auto pb-1">
                {days.map((d) => (
                  <button type="button" key={d.id} className={day === d.id ? 'chip-on' : 'chip'} onClick={() => setDay(d.id)}>
                    {d.label}
                  </button>
                ))}
              </div>
            </div>
            <textarea
              className="input h-[76px] resize-none py-3"
              placeholder="Комментарий: год, цвет, нужна ли доставка машины"
              value={comment}
              onChange={(e) => setComment(e.target.value)}
              maxLength={500}
            />
            <input className="hidden" tabIndex={-1} autoComplete="off" value={hp} onChange={(e) => setHp(e.target.value)} name="website" aria-hidden />
            {err && <div className="text-sm text-warn">{err}</div>}
            <button className="btn-primary w-full" disabled={state === 'sending'}>
              {state === 'sending' ? 'Отправляем...' : 'Записаться'}
            </button>
            <p className="text-center text-[12px] text-muted">Мастер перезвонит и подтвердит время</p>
          </form>
        ) : (
          <div className="space-y-3">
            <div className="flex items-center gap-3 rounded-card border border-line bg-bg p-3.5">
              <span className="grid h-10 w-10 shrink-0 place-items-center rounded-full bg-ok text-bg">
                <IconCheck size={22} />
              </span>
              <div className="text-[14px] leading-snug">
                <b>Заявка принята.</b> Мастер перезвонит и подтвердит время.
              </div>
            </div>
            <div className="grid grid-cols-2 gap-2">
              <a className="btn-primary" href={config.telegramUrl} target="_blank" rel="noopener">
                <IconTelegram size={19} /> Telegram
              </a>
              <a className="btn-ghost" href={config.viber}>
                <IconViber size={19} /> Viber
              </a>
            </div>
            <button className="btn-ghost w-full" onClick={onClose}>
              Закрыть
            </button>
          </div>
        )}
      </div>
    </div>
  );
}
