// Заявка с сайта уходит в HTTP API бота: относительный адрес ../api/lead
// (/demo/lightdetailing/site/ -> /demo/lightdetailing/api/lead). Nginx проксирует его на бота (см. bot/README.md).
// Если бот не задеплоен - показываем успех и ссылки на Telegram / Viber студии.
export type LeadPayload = {
  kind: 'work' | 'consult';
  name: string;
  phone: string;
  model?: string;
  packages?: string[];
  extras?: string[];
  estimate?: string;
  day?: string;
  comment?: string;
  website?: string; // honeypot
};
export type LeadResult = { id: string; delivered: boolean };

export async function sendLead(payload: LeadPayload): Promise<LeadResult> {
  const ctl = new AbortController();
  const t = setTimeout(() => ctl.abort(), 4000);
  try {
    const res = await fetch(new URL('../api/lead', window.location.href).toString(), {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(payload),
      signal: ctl.signal,
    });
    if (res.ok && res.headers.get('content-type')?.includes('json')) {
      const data = (await res.json()) as { id?: string | number };
      if (data.id !== undefined) return { id: String(data.id), delivered: true };
    }
  } catch {
    /* API ещё нет - мягкий фолбэк */
  } finally {
    clearTimeout(t);
  }
  return { id: `w${Date.now().toString(36)}`, delivered: false };
}
