// Расчёт цены и срока. Чистые функции без импортов: тот же код проверяется
// скриптом scripts/check-pricing.ts на примерах из pricing.json (их же проверяет pytest бота).
export type Range = [number, number];
export type BodyClass = { id: string; name: string; hint: string };
export type Package = {
  id: string;
  name: string;
  short: string;
  group: string;
  what: string;
  days: Range;
  prices: Record<string, Range>;
};
export type Extra = { id: string; name: string; price: Range; days?: number };
export type Model = { id: string; brand: string; name: string; class: string; aliases?: string[] };
export type Example = { model: string; packages: string[]; extras: string[]; price: Range; days: Range };
export type Pricing = {
  currency: string;
  note: string;
  classes: BodyClass[];
  packages: Package[];
  extras: Extra[];
  rules: { exclusiveGroups: string[]; daysExtraPerPackage: number };
  popular: string[];
  models: Model[];
  examples: Example[];
};
export type Estimate = {
  price: Range;
  days: Range;
  lines: { name: string; price: Range }[];
};

export const norm = (s: string) =>
  s
    .toLowerCase()
    .replace(/ё/g, 'е')
    .replace(/[^a-zа-я0-9]+/g, ' ')
    .trim();

const hay = (m: Model) => {
  const h = norm([m.brand, m.name, ...(m.aliases ?? [])].join(' '));
  return h + ' ' + h.replace(/ /g, '');
};

/** Поиск по подстроке: «x50», «белджи х50» (кириллическая х), «монжаро», «lixiang l7». */
export function searchModels(p: Pricing, q: string, limit = 8): Model[] {
  const parts = norm(q).split(' ').filter(Boolean);
  if (!parts.length) return [];
  const hit = (h: string, t: string) => h.includes(t) || h.includes(t.replace(/х/g, 'x'));
  return p.models.filter((m) => parts.every((t) => hit(hay(m), t))).slice(0, limit);
}

/** Выбор пакета: плёночные пакеты взаимоисключающие, остальные складываются. */
export function togglePackage(p: Pricing, selected: string[], id: string): string[] {
  if (selected.includes(id)) return selected.filter((x) => x !== id);
  const pkg = p.packages.find((x) => x.id === id);
  if (!pkg) return selected;
  const exclusive = p.rules.exclusiveGroups.includes(pkg.group);
  const rest = exclusive
    ? selected.filter((x) => p.packages.find((y) => y.id === x)?.group !== pkg.group)
    : selected;
  return p.packages.map((x) => x.id).filter((x) => x === id || rest.includes(x));
}

export function estimate(p: Pricing, classId: string, packageIds: string[], extraIds: string[]): Estimate | null {
  const pkgs = p.packages.filter((x) => packageIds.includes(x.id));
  const extras = p.extras.filter((x) => extraIds.includes(x.id));
  if (!pkgs.length && !extras.length) return null;
  const lines = [
    ...pkgs.map((x) => ({ name: x.name, price: x.prices[classId] })),
    ...extras.map((x) => ({ name: x.name, price: x.price })),
  ];
  const price: Range = [lines.reduce((s, l) => s + l.price[0], 0), lines.reduce((s, l) => s + l.price[1], 0)];
  const lo = pkgs.length ? Math.max(...pkgs.map((x) => x.days[0])) : 1;
  const hi =
    (pkgs.length ? Math.max(...pkgs.map((x) => x.days[1])) : 1) +
    Math.max(0, pkgs.length - 1) * p.rules.daysExtraPerPackage +
    extras.reduce((s, x) => s + (x.days ?? 0), 0);
  return { price, days: [lo, Math.max(lo, hi)], lines };
}

export const money = (n: number) => String(n).replace(/\B(?=(\d{3})+(?!\d))/g, ' ');
export const rangeLabel = (r: Range, cur = 'BYN') => `${money(r[0])}-${money(r[1])} ${cur}`;

export function plural(n: number, one: string, few: string, many: string) {
  const m10 = n % 10;
  const m100 = n % 100;
  if (m10 === 1 && m100 !== 11) return one;
  if (m10 >= 2 && m10 <= 4 && (m100 < 12 || m100 > 14)) return few;
  return many;
}
export const daysLabel = (r: Range) =>
  r[0] === r[1] ? `${r[0]} ${plural(r[0], 'день', 'дня', 'дней')}` : `${r[0]}-${r[1]} ${plural(r[1], 'день', 'дня', 'дней')}`;
