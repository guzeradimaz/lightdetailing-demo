/** @type {import('next').NextConfig} */
// basePath: сайт живёт по адресу guzerchuk.site/demo/lightdetailing/site/ (в корне /demo/lightdetailing/ лежит КП и эмуляторы).
// Для своего домена уберите basePath: NEXT_PUBLIC_BASE_PATH="" npm run build.
const basePath = process.env.NEXT_PUBLIC_BASE_PATH ?? '/demo/lightdetailing/site';

const nextConfig = {
  output: 'export',
  basePath,
  trailingSlash: true,
  images: { unoptimized: true },
  env: { NEXT_PUBLIC_BASE_PATH: basePath },
};

export default nextConfig;
