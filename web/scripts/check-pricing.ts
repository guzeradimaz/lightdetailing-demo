// node --experimental-strip-types scripts/check-pricing.ts
// Сверяет lib/pricing.ts с примерами из data/pricing.json (те же примеры проверяет pytest бота).
import { readFileSync } from 'node:fs';
import { estimate, type Pricing } from '../lib/pricing.ts';

const p = JSON.parse(readFileSync(new URL('../data/pricing.json', import.meta.url), 'utf8')) as Pricing;
let bad = 0;
for (const ex of p.examples) {
  const m = p.models.find((x) => x.id === ex.model);
  const e = m && estimate(p, m.class, ex.packages, ex.extras);
  const ok = !!e && e.price.join() === ex.price.join() && e.days.join() === ex.days.join();
  if (!ok) bad++;
  console.log(ok ? 'ok ' : 'BAD', ex.model, ex.packages.join('+'), e?.price, e?.days);
}
const classes = new Set(p.classes.map((c) => c.id));
for (const m of p.models) if (!classes.has(m.class)) (bad++, console.log('BAD class', m.id));
for (const pk of p.packages) for (const c of classes) if (!pk.prices[c]) (bad++, console.log('BAD price', pk.id, c));
console.log(`${p.models.length} models, ${p.packages.length} packages, ${p.extras.length} extras`);
process.exit(bad ? 1 : 0);
