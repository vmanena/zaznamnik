const key = "zaznamnik-v37";
self.oninstall = (e) =>
  e.waitUntil(
    caches
      .open(key)
      .then((c) =>
        c.addAll([
          "./",
          "index.html",
          "jak-to-funguje/",
          "jak-to-funguje/zaznam.svg",
          "jak-to-funguje/instalace.svg",
          "app.js",
          "icon.svg",
          "wtfpl-badge.svg",
          "icon-192.png",
          "icon-512.png",
          "manifest.webmanifest",
          "latin.woff2",
          "latin-ext.woff2",
        ]),
      ),
  );
self.onactivate = (e) =>
  e.waitUntil(
    caches
      .keys()
      .then((keys) =>
        Promise.all(
          keys
            .filter((k) => k.startsWith("zaznamnik-") && k !== key)
            .map((k) => caches.delete(k)),
        ),
      ),
  );
self.onfetch = (e) => {
  if (
    new URL(e.request.url).origin === location.origin &&
    e.request.method === "GET"
  )
    e.respondWith(
      caches
        .open(key)
        .then(async (c) => (await c.match(e.request)) || fetch(e.request)),
    );
};
