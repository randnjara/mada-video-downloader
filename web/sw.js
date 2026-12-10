// Service worker : permet l'installation de l'app (PWA) et affiche une page "Démarrer"
// quand le service local (web_server.py) ne tourne pas.
const VERSION = "mada-v5";
const OFFLINE = ["offline.html", "icon-192.png"];

self.addEventListener("install", (e) => {
  e.waitUntil(caches.open(VERSION).then((c) => c.addAll(OFFLINE)).then(() => self.skipWaiting()));
});

self.addEventListener("activate", (e) => {
  e.waitUntil(
    caches.keys()
      .then((keys) => Promise.all(keys.filter((k) => k !== VERSION).map((k) => caches.delete(k))))
      .then(() => self.clients.claim())
  );
});

self.addEventListener("fetch", (e) => {
  const req = e.request;
  if (req.method !== "GET") return;
  const url = new URL(req.url);
  if (url.pathname.startsWith("/api/")) return; // toujours le réseau
  if (req.mode === "navigate") {
    // service arrêté -> page qui le démarre et recharge l'app automatiquement
    e.respondWith(fetch(req).catch(() => caches.match("offline.html")));
    return;
  }
  e.respondWith(fetch(req).catch(() => caches.match(req)));
});
