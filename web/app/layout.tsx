import type { Metadata, Viewport } from 'next';
import './globals.css';
import { config } from '@/lib/data';

const SITE = config.siteUrl;
const title = `${config.brand} - оклейка плёнкой, полировка и керамика в Минске (демо)`;
const description = `Калькулятор цены оклейки по марке машины, запись и фотоотчёт по каждому этапу. ${config.city}, ${config.address}. Демо-концепт.`;

export const metadata: Metadata = {
  metadataBase: new URL(SITE),
  title,
  description,
  robots: { index: false, follow: false },
  openGraph: {
    type: 'website',
    url: SITE,
    title,
    description,
    locale: 'ru_RU',
    images: [{ url: 'https://guzerchuk.site/demo/lightdetailing/img/og.jpg', width: 1200, height: 630, alt: config.brand }],
  },
  icons: { icon: `${process.env.NEXT_PUBLIC_BASE_PATH ?? ''}/icon.svg` },
};

export const viewport: Viewport = { width: 'device-width', initialScale: 1, themeColor: '#09090B' };

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="ru">
      <head>
        <link rel="preconnect" href="https://fonts.googleapis.com" />
        <link rel="preconnect" href="https://fonts.gstatic.com" crossOrigin="" />
        <link
          rel="stylesheet"
          href="https://fonts.googleapis.com/css2?family=Manrope:wght@400;500;600;700;800&family=Unbounded:wght@500;600;700&display=swap"
        />
      </head>
      <body>{children}</body>
    </html>
  );
}
