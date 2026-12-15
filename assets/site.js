// Gallery header controls: the Sim Insights button and the light/dark switch.
// Sim Insights: click the button, type the password in the box that opens beside it, press Enter.
// The password is checked by decrypting insights/data.enc.json here in the browser; once it works,
// this tab goes straight to Insights until the tab is closed (sessionStorage), then it locks again.
(function () {
  const root = new URL("..", document.currentScript.src); // the site root, from assets/site.js
  const row = document.querySelector(".header-row");
  if (!row) return;
  const insightsUrl = new URL("insights/", root).href;
  const store = {
    get: k => { try { return sessionStorage.getItem(k); } catch (e) { return null; } },
    set: (k, v) => { try { sessionStorage.setItem(k, v); } catch (e) {} },
  };

  const box = document.createElement("div");
  box.className = "head-actions";
  box.innerHTML = `
    <form class="si-form" autocomplete="off">
      <a class="head-btn si-btn" href="${insightsUrl}" title="Open Sim Insights">
        <svg viewBox="0 0 24 24" aria-hidden="true"><path d="M4 20V10M10 20V4M16 20v-7M22 20H2"/></svg>Sim Insights
      </a>
      <span class="si-pw"><input type="password" placeholder="Password, then Enter" aria-label="Sim Insights password" autocomplete="current-password" tabindex="-1"></span>
    </form>
    <button class="head-btn theme-btn" type="button">
      <svg class="sun" viewBox="0 0 24 24" aria-hidden="true"><circle cx="12" cy="12" r="4.2"/><path d="M12 2.5v2.6M12 18.9v2.6M2.5 12h2.6M18.9 12h2.6M5.3 5.3l1.8 1.8M16.9 16.9l1.8 1.8M5.3 18.7l1.8-1.8M16.9 7.1l1.8-1.8"/></svg>
      <svg class="moon" viewBox="0 0 24 24" aria-hidden="true"><path d="M20 14.6A8.2 8.2 0 0 1 9.4 4a8.2 8.2 0 1 0 10.6 10.6z"/></svg>
    </button>`;
  row.appendChild(box);

  // ---- Sim Insights ----
  const form = box.querySelector(".si-form"), link = box.querySelector(".si-btn"), input = box.querySelector("input");
  const open = on => {
    form.classList.toggle("open", on);
    input.tabIndex = on ? 0 : -1;
    if (on) setTimeout(() => input.focus(), 60); else { input.value = ""; form.classList.remove("bad"); input.placeholder = "Password, then Enter"; }
  };
  const b64 = s => Uint8Array.from(atob(s), c => c.charCodeAt(0));
  const toB64 = buf => btoa(String.fromCharCode(...new Uint8Array(buf)));
  async function unlock(pw) {
    const e = await (await fetch(new URL("insights/data.enc.json", root), { cache: "no-store" })).json();
    const base = await crypto.subtle.importKey("raw", new TextEncoder().encode(pw), "PBKDF2", false, ["deriveKey"]);
    const key = await crypto.subtle.deriveKey({ name: "PBKDF2", salt: b64(e.salt), iterations: e.iter, hash: "SHA-256" },
      base, { name: "AES-GCM", length: 256 }, true, ["decrypt"]);
    await crypto.subtle.decrypt({ name: "AES-GCM", iv: b64(e.iv) }, key, b64(e.ct)); // throws if the password is wrong
    store.set("si-pw", pw);
    store.set("si-key", JSON.stringify({ salt: e.salt, k: toB64(await crypto.subtle.exportKey("raw", key)) }));
  }

  link.addEventListener("click", ev => {
    if (store.get("si-pw")) return;           // already unlocked in this tab: just go
    ev.preventDefault();
    if (!form.classList.contains("open")) open(true);
    else if (input.value) form.requestSubmit(); else open(false);
  });
  form.addEventListener("submit", async ev => {
    ev.preventDefault();
    const pw = input.value;
    if (!pw || form.classList.contains("busy")) return;
    form.classList.add("busy"); form.classList.remove("bad"); input.readOnly = true;
    try {
      await unlock(pw);
      location.href = insightsUrl;
    } catch (e) {
      form.classList.remove("busy"); input.readOnly = false;
      void form.offsetWidth; form.classList.add("bad");
      input.value = "";
      input.placeholder = e && e.name === "OperationError" ? "Wrong password" : "Could not reach Insights";
      input.focus();
    }
  });
  input.addEventListener("keydown", ev => { if (ev.key === "Escape") { open(false); link.focus(); } });
  document.addEventListener("click", ev => { if (!form.contains(ev.target) && !input.value && !form.classList.contains("busy")) open(false); });
  if (location.hash === "#insights") {          // sent here by Insights when this tab is not unlocked
    history.replaceState(null, "", location.pathname + location.search);
    if (!store.get("si-pw")) open(true);
  }

  // ---- light / dark ----
  const btn = box.querySelector(".theme-btn");
  const label = () => {
    const light = document.documentElement.dataset.theme !== "dark";
    btn.title = light ? "Switch to dark mode" : "Switch to light mode";
    btn.setAttribute("aria-label", btn.title);
  };
  btn.addEventListener("click", () => {
    const next = document.documentElement.dataset.theme === "dark" ? "light" : "dark";
    document.documentElement.dataset.theme = next;
    try { localStorage.setItem("lof-gallery-theme", next); } catch (e) {}
    label();
  });
  label();
})();
