/* ClipsVault Service Worker — Enables Installable PWA, Share Target & Offline Fallback */
const CACHE_NAME = "clipsvault-shell-v9";
const SHELL_ASSETS = [
  "/static/styles.css?v=9",
  "/static/app.js?v=9",
  "/static/icons/icon-192.png",
  "/static/icons/icon-512.png",
  "/manifest.webmanifest",
];

const OFFLINE_HTML = `<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width,initial-scale=1" />
  <title>ClipsVault — Offline</title>
  <style>
    body{margin:0;min-height:100vh;display:grid;place-items:center;background:#090b10;color:#f4f6fb;font-family:system-ui,-apple-system,sans-serif;padding:24px;text-align:center}
    .card{max-width:360px;background:#11141d;border:1px solid rgba(255,255,255,.1);border-radius:20px;padding:28px 24px}
    h1{margin:0 0 8px;font-size:1.25rem}
    p{margin:0 0 20px;color:#9aa4b6;font-size:.92rem;line-height:1.5}
    button{background:linear-gradient(135deg,#6366f1,#8b5cf6);color:#fff;border:none;border-radius:12px;padding:12px 22px;font-weight:700;font-size:.95rem;cursor:pointer}
  </style>
</head>
<body>
  <div class="card">
    <h1>You're Offline</h1>
    <p>ClipsVault needs an internet connection to fetch and download videos. Reconnect and tap Retry.</p>
    <button onclick="location.reload()">Retry</button>
  </div>
</body>
</html>`;

self.addEventListener("install", (event) => {
  event.waitUntil(
    caches.open(CACHE_NAME).then((cache) => cache.addAll(SHELL_ASSETS)).catch(() => {})
  );
  self.skipWaiting();
});

self.addEventListener("activate", (event) => {
  event.waitUntil(
    caches.keys().then((keys) =>
      Promise.all(keys.filter((k) => k !== CACHE_NAME).map((k) => caches.delete(k)))
    )
  );
  self.clients.claim();
});

self.addEventListener("fetch", (event) => {
  const req = event.request;
  if (req.method !== "GET") return;

  const url = new URL(req.url);
  if (url.origin !== self.location.origin) return;

  // Never intercept live API calls or APK/media downloads
  if (url.pathname.startsWith("/api/") || url.pathname.startsWith("/download/")) {
    return;
  }

  // Network-first for HTML navigation so SSR SEO pages & updates stay fresh
  if (req.mode === "navigate" || (req.headers.get("accept") || "").includes("text/html")) {
    event.respondWith(
      fetch(req)
        .then((resp) => resp)
        .catch(() => new Response(OFFLINE_HTML, { headers: { "Content-Type": "text/html; charset=utf-8" } }))
    );
    return;
  }

  // Stale-while-revalidate for static assets
  if (url.pathname.startsWith("/static/")) {
    event.respondWith(
      caches.match(req).then((cached) => {
        const net = fetch(req)
          .then((resp) => {
            if (resp && resp.ok) {
              const copy = resp.clone();
              caches.open(CACHE_NAME).then((c) => c.put(req, copy));
            }
            return resp;
          })
          .catch(() => cached);
        return cached || net;
      })
    );
  }
});
