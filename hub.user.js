// ==UserScript==
// @name         Roblox Hub server helper
// @version      1.0
// @match        https://jeremy16w.github.io/roblox-hub/*
// @grant        GM_xmlhttpRequest
// @connect      games.roblox.com
// @updateURL    https://jeremy16w.github.io/roblox-hub/hub.user.js
// @downloadURL  https://jeremy16w.github.io/roblox-hub/hub.user.js
// ==/UserScript==
document.documentElement.dataset.helper = "1";
addEventListener("message", e => {
  if (e.origin !== location.origin || e.data?.hub !== "servers") return;
  const place = Number(e.data.place);
  const reply = x => postMessage({ hub: "result", place, ...x }, location.origin);
  GM_xmlhttpRequest({
    url: `https://games.roblox.com/v1/games/${place}/servers/Public?limit=100`,
    timeout: 15000,
    onload: r => {
      if (r.status !== 200) return reply({ error: r.status === 429 ? "Roblox says too many requests. Wait a minute." : "Roblox error " + r.status });
      try { reply({ servers: JSON.parse(r.responseText).data }); } catch { reply({ error: "Unreadable answer from Roblox." }); }
    },
    onerror: () => reply({ error: "Could not reach Roblox. Is WARP on?" }),
    ontimeout: () => reply({ error: "Roblox took too long." })
  });
});
