import { defineConfig } from 'vite';
import fs from 'node:fs';
import { fileURLToPath } from 'node:url';
import { VitePWA } from 'vite-plugin-pwa';
import trailContent from './trail-content.js';

const here = (p) => fileURLToPath(new URL(p, import.meta.url));

export default defineConfig({
  base: './',
  plugins: [
    trailContent(),
    // The trail installs like an app on a phone, tablet or computer and keeps working offline.
    // A new version is picked up by itself the next time the trail is opened online.
    VitePWA({
      registerType: 'autoUpdate',
      injectRegister: 'script-defer',
      manifest: {
        name: 'The Conversion Trail',
        short_name: 'Conversion Trail',
        description: 'A teaching walk through converting a Pennsylvania LLC into a Delaware corporation, with Wilma the black Lab.',
        start_url: './',
        scope: './',
        display: 'standalone',
        orientation: 'any',
        background_color: '#1d2a14',
        theme_color: '#1d2a14',
        icons: [
          { src: 'icons/icon-192.png', sizes: '192x192', type: 'image/png' },
          { src: 'icons/icon-512.png', sizes: '512x512', type: 'image/png' },
          { src: 'icons/maskable-512.png', sizes: '512x512', type: 'image/png', purpose: 'maskable' },
        ],
      },
      workbox: {
        // Without these two, a new version waits until every open trail tab is closed, so a reload
        // keeps showing the old one. With them, the next load shows the new version.
        skipWaiting: true,
        clientsClaim: true,
        // The page, its code and its fonts are saved on the first visit. Pictures are not listed here, because this
        // list is always downloaded afresh and a visitor would pay for every picture twice: they are kept as they
        // are used (runtimeCaching below), and the page hands over the ones it loaded before the helper was up
        // (keepArt in index.html). The Word templates are saved the first time they are used.
        globPatterns: ['index.html', 'assets/**/*.{js,css}', 'js/**/*.js', 'fonts/*.woff2', 'icons/icon-192.png'],
        globIgnores: ['admin/**'],
        maximumFileSizeToCacheInBytes: 4 * 1024 * 1024,
        navigateFallback: 'index.html',
        // The saved page answers for the front page only. Every other address (the /admin editor, a mistyped one) goes to the network.
        navigateFallbackAllowlist: [/^\/(index(\.html)?)?(\?.*)?$/],
        cleanupOutdatedCaches: true,
        runtimeCaching: [
          { urlPattern: /\/img\/2x\/.*\.webp$/, handler: 'CacheFirst', options: { cacheName: 'trail-art-2x', expiration: { maxEntries: 40 } } },
          { urlPattern: /\/img\/dos-\d+\.webp(\?.*)?$/, handler: 'CacheFirst', options: { cacheName: 'trail-doc-pictures', expiration: { maxEntries: 40 } } },
          { urlPattern: /\/img\/.*\.webp$/, handler: 'StaleWhileRevalidate', options: { cacheName: 'trail-art', expiration: { maxEntries: 120 } } },
          { urlPattern: /\/templates\/.*$/, handler: 'StaleWhileRevalidate', options: { cacheName: 'trail-templates', expiration: { maxEntries: 40 } } },
        ],
      },
    }),
    // The /admin editor is not part of the installable trail: keep the app's manifest and
    // offline helper off that page.
    {
      name: 'admin-without-pwa',
      apply: 'build',
      enforce: 'post',
      closeBundle() {
        const file = here('./dist/admin/index.html');
        if (!fs.existsSync(file)) return;
        const html = fs.readFileSync(file, 'utf8')
          .replace(/<link rel="manifest"[^>]*>/g, '')
          .replace(/<script id="vite-plugin-pwa:register-sw"[^>]*><\/script>/g, '');
        fs.writeFileSync(file, html);
      },
    },
  ],
  build: {
    outDir: 'dist',
    assetsInlineLimit: 0,
    rollupOptions: {
      // The trail itself, and the content editor at /admin.
      input: { main: here('./index.html'), admin: here('./admin/index.html') },
    },
  },
});
