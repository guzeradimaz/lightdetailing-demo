import type { Config } from 'tailwindcss';

const config: Config = {
  content: ['./app/**/*.{ts,tsx}', './components/**/*.{ts,tsx}'],
  theme: {
    extend: {
      colors: {
        bg: 'var(--bg)',
        surface: 'var(--surface)',
        raised: 'var(--raised)',
        line: 'var(--line)',
        ink: 'var(--ink)',
        ink2: 'var(--ink2)',
        muted: 'var(--muted)',
        accent: 'var(--accent)',
        'accent-ink': 'var(--accent-ink)',
        ice: 'var(--ice)',
        ok: 'var(--ok)',
        warn: 'var(--warn)',
      },
      fontFamily: {
        sans: ['Manrope', 'system-ui', 'sans-serif'],
        head: ['Unbounded', 'system-ui', 'sans-serif'],
      },
      height: { btn: 'var(--btn-h)' },
      borderRadius: { card: '18px', btn: '12px' },
    },
  },
  plugins: [],
};
export default config;
