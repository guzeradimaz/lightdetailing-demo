import pricingJson from '@/data/pricing.json';
import configJson from '@/data/config.json';
import type { Pricing } from './pricing';

export const pricing = pricingJson as unknown as Pricing;
export const config = configJson;
export type Stage = (typeof configJson.stages)[number];

export const BASE = process.env.NEXT_PUBLIC_BASE_PATH ?? '';
export const img = (name: string) => `${BASE}/img/${name}`;
