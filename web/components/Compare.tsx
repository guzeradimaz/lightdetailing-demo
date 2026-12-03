'use client';

import { useState } from 'react';

/** Слайдер «до / после». В демо обе картинки - заглушки с Wikimedia Commons. */
export default function Compare({ before, after, alt }: { before: string; after: string; alt: string }) {
  const [p, setP] = useState(50);
  return (
    <div className="relative aspect-[4/3] select-none overflow-hidden rounded-card border border-line bg-raised" style={{ touchAction: 'pan-y' }}>
      <img src={after} alt={`${alt}: после`} className="absolute inset-0 h-full w-full object-cover" />
      <img
        src={before}
        alt={`${alt}: до`}
        className="absolute inset-0 h-full w-full object-cover"
        style={{ clipPath: `inset(0 ${100 - p}% 0 0)`, filter: 'grayscale(.55) brightness(.78) contrast(.9) blur(.4px)' }}
      />
      <div className="pointer-events-none absolute inset-y-0 w-0.5 bg-white" style={{ left: `${p}%` }} />
      <div
        className="pointer-events-none absolute top-1/2 grid h-9 w-9 -translate-x-1/2 -translate-y-1/2 place-items-center rounded-full bg-white text-[13px] font-bold text-black"
        style={{ left: `${p}%` }}
      >
        ⇆
      </div>
      <span className="absolute bottom-2.5 left-2.5 rounded-md bg-black/70 px-2 py-1 text-[11px] font-bold tracking-wider">ДО</span>
      <span className="absolute bottom-2.5 right-2.5 rounded-md bg-accent px-2 py-1 text-[11px] font-bold tracking-wider text-accent-ink">ПОСЛЕ</span>
      <input
        type="range"
        min={0}
        max={100}
        value={p}
        onChange={(e) => setP(+e.target.value)}
        aria-label="До и после"
        className="absolute inset-0 h-full w-full cursor-ew-resize opacity-0"
      />
    </div>
  );
}
