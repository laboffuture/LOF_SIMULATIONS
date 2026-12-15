(function () {
  'use strict';

  const API = String(window.SANTA_API || '').trim();
  const TOKEN_KEY = 'secretSanta.token';
  const HOST_KEY = 'secretSanta.host';
  const EMOJIS = ['🎅', '🤶', '🦌', '⛄', '🎄', '🎁', '🔔', '⭐', '❄️', '🍪', '🥛', '🧦', '🧣', '🧤', '🎀', '🍬',
    '🍭', '🍫', '☕', '🥧', '🧁', '🍩', '🐧', '🦊', '🦉', '🐱', '🐶', '🐰', '🐼', '🐨', '🦁', '🐯',
    '🐸', '🐙', '🦄', '🐢', '🦋', '🌲', '🛷', '⛸️', '🎿', '🎶', '🎸', '🎨', '📚', '🧸', '🚀', '🌈',
    '🍀', '🍓', '🍒', '🍉', '🍍', '🥨', '🎈', '🪁', '🏔️', '🌟', '🕯️', '🍰', '🐻', '🐝'];

  const main = document.getElementById('app');
  const heroEl = document.getElementById('hero');
  const toastEl = document.getElementById('toast');
  let state = null;
  let tab = 'join';
  let picked = '';
  let pollTimer = null;

  /* ---------- utils ---------- */

  const esc = s => String(s == null ? '' : s).replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' })[c]);

  function linkify(raw) {
    return String(raw || '').split(/(https?:\/\/[^\s<>"]+|www\.[^\s<>"]+)/g).map((part, i) => {
      if (i % 2 === 0) return esc(part);
      let url = part, tail = '';
      while (/[.,!?:)\]'"]$/.test(url)) { tail = url.slice(-1) + tail; url = url.slice(0, -1); }
      const href = /^www\./i.test(url) ? 'https://' + url : url;
      let label = url.replace(/^https?:\/\/(www\.)?/i, '');
      if (label.length > 48) label = label.slice(0, 45) + '…';
      return `<a href="${esc(href)}" target="_blank" rel="noopener noreferrer nofollow">🔗 ${esc(label)}</a>${esc(tail)}`;
    }).join('').replace(/\n/g, '<br>');
  }

  function fmtDate(d) {
    if (!d) return '';
    const dt = new Date(d + 'T00:00:00');
    return isNaN(dt) ? d : dt.toLocaleDateString(undefined, { weekday: 'short', day: 'numeric', month: 'long', year: 'numeric' });
  }
  function fmtTime(t) {
    if (!/^\d{1,2}:\d{2}$/.test(t || '')) return t || '';
    const [h, m] = t.split(':').map(Number);
    return new Date(2000, 0, 1, h, m).toLocaleTimeString(undefined, { hour: 'numeric', minute: '2-digit' });
  }

  let toastTimer;
  function toast(msg, bad) {
    toastEl.textContent = msg;
    toastEl.className = 'show' + (bad ? ' bad' : '');
    clearTimeout(toastTimer);
    toastTimer = setTimeout(() => { toastEl.className = ''; }, 3200);
  }

  const getToken = () => localStorage.getItem(TOKEN_KEY);
  const setToken = t => t ? localStorage.setItem(TOKEN_KEY, t) : localStorage.removeItem(TOKEN_KEY);

  async function api(action, data) {
    const res = await fetch(API, { method: 'POST', body: JSON.stringify(Object.assign({ action }, data || {})) });
    if (!res.ok) throw new Error('Server error (' + res.status + ')');
    const j = await res.json();
    if (!j.ok) throw new Error(j.error || 'Something went wrong');
    return j;
  }

  async function busy(btn, fn) {
    if (btn) btn.disabled = true;
    try { await fn(); } catch (e) { toast(e.message, true); } finally { if (btn && btn.isConnected) btn.disabled = false; }
  }

  /* ---------- snow ---------- */

  (function snow() {
    const box = document.querySelector('.snow');
    if (!box) return;
    let html = '';
    for (let i = 0; i < 28; i++) {
      const size = 2 + Math.random() * 4;
      html += `<span style="left:${Math.random() * 100}%;width:${size}px;height:${size}px;animation-duration:${6 + Math.random() * 8}s;animation-delay:${-Math.random() * 14}s"></span>`;
    }
    box.innerHTML = html;
  })();

  /* ---------- hero ---------- */

  function renderHero(ev) {
    const chips = [];
    if (ev.budget) chips.push('💰 Budget ' + esc(ev.budget));
    if (ev.date) chips.push('📅 ' + esc(fmtDate(ev.date)));
    if (ev.time) chips.push('🕖 ' + esc(fmtTime(ev.time)));
    if (ev.venue) chips.push('📍 ' + esc(ev.venue));
    let countdown = '';
    if (ev.date) {
      const days = Math.ceil((new Date(ev.date + 'T00:00:00') - new Date().setHours(0, 0, 0, 0)) / 864e5);
      if (days > 1) countdown = `${days} days to go`;
      else if (days === 1) countdown = 'Tomorrow!';
      else if (days === 0) countdown = "It's today! 🎉";
    }
    document.title = ev.title || 'Secret Santa';
    heroEl.innerHTML = `
      <p class="eyebrow">🎄 Secret Santa</p>
      <h1>${esc(ev.title || 'Secret Santa')}</h1>
      ${chips.length ? `<ul class="chips">${chips.map(c => `<li>${c}</li>`).join('')}</ul>` : ''}
      ${ev.notes ? `<p class="notes">${esc(ev.notes)}</p>` : ''}
      ${countdown ? `<span class="countdown">${countdown}</span>` : ''}`;
  }

  /* ---------- main views ---------- */

  function card(inner, cls) { return `<section class="card ${cls || ''}">${inner}</section>`; }

  function statusCard() {
    const s = state, pct = Math.min(100, Math.round((s.count / Math.max(1, s.limit)) * 100));
    const left = Math.max(0, s.limit - s.count);
    const right = s.drawn ? 'Names drawn 🎁' : left ? `${left} spot${left === 1 ? '' : 's'} left` : 'Everyone is in';
    return card(`
      <div class="row between"><strong>${s.count} of ${s.limit} joined</strong><span class="muted">${right}</span></div>
      <div class="bar"><span style="width:${pct}%"></span></div>
      ${s.people.length ? `<div class="faces">${s.people.map(p => `<span title="${esc(p.name)}">${esc(p.emoji)}</span>`).join('')}</div>` : '<p class="muted small-text">Be the first to join!</p>'}`);
  }

  function joinForm() {
    const s = state;
    if (!s.open) {
      const why = s.drawn ? 'Names have already been drawn.' : s.count >= s.limit ? 'All spots are taken.' : 'Sign-ups are closed right now.';
      return `<p class="muted">${why} Already joined? Use <strong>Sign in</strong>.</p>`;
    }
    const taken = new Set(s.takenEmojis);
    if (taken.has(picked)) picked = '';
    const nameField = s.nameMode === 'list'
      ? `<label>Your name<select name="name" required><option value="">Choose your name…</option>${s.names.map(n => `<option value="${esc(n)}">${esc(n)}</option>`).join('')}</select></label>`
      : `<label>Your name<input name="name" maxlength="40" autocomplete="name" required></label>`;
    return `
    <form id="join" class="stack" novalidate>
      ${nameField}
      <label>Email<input name="email" type="email" autocomplete="email" inputmode="email" maxlength="120" required><span class="hint">Everyone in the group can see it.</span></label>
      <div class="stack" style="gap:6px">
        <span style="font-weight:600;font-size:.92rem">Pick your emoji</span>
        <div class="emojis" role="radiogroup" aria-label="Profile emoji">
          ${EMOJIS.map(e => `<button type="button" role="radio" aria-checked="${e === picked}" data-emoji="${e}" ${taken.has(e) ? 'disabled title="Taken"' : ''}>${e}</button>`).join('')}
        </div>
      </div>
      <label>Passcode<input name="pin" type="password" minlength="4" maxlength="64" autocomplete="new-password" required><span class="hint">At least 4 characters. You'll use it with your email to sign in on another device.</span></label>
      <label>Wishlist <span class="hint">(optional, you can change it later)</span><textarea name="wish" maxlength="2000" rows="4" placeholder="Things you'd love, sizes, favourite colours… Paste product links too."></textarea></label>
      <p class="error" id="join-err"></p>
      <button class="btn primary">Join Secret Santa</button>
    </form>`;
  }

  function signInForm() {
    return `
    <form id="signin" class="stack">
      <label>Email<input name="email" type="email" autocomplete="email" inputmode="email" required></label>
      <label>Passcode<input name="pin" type="password" autocomplete="current-password" required></label>
      <p class="error" id="signin-err"></p>
      <button class="btn primary">Sign in</button>
      <p class="hint">Forgot your passcode? Ask the host to set a new one.</p>
    </form>`;
  }

  function authCard() {
    return card(`
      <div class="tabs" role="tablist">
        <button role="tab" data-tab="join" aria-selected="${tab === 'join'}">Join</button>
        <button role="tab" data-tab="signin" aria-selected="${tab === 'signin'}">Sign in</button>
      </div>
      ${tab === 'join' ? joinForm() : signInForm()}`);
  }

  function memberCards() {
    const s = state, me = s.me;
    let html = card(`<div class="me-bar"><span class="who"><span class="emo">${esc(me.emoji)}</span><span><strong>${esc(me.name)}</strong><br><span class="muted small-text">${esc(me.email)}</span></span></span>
      <button class="btn ghost small" id="signout">Sign out</button></div>`);

    if (s.drawn && s.match) {
      const m = s.match;
      html += card(`
        <p class="eyebrow muted">You're the Secret Santa for</p>
        <div class="big">${esc(m.emoji)}</div>
        <h2>${esc(m.name)}</h2>
        <a href="mailto:${esc(m.email)}">${esc(m.email)}</a>
        <div class="wish">${m.wish ? linkify(m.wish) : '<span class="muted">No wishlist yet. Check back later.</span>'}</div>
        <p class="muted small-text" style="margin-top:12px">🤫 Keep it secret!${s.event.budget ? ' Budget: ' + esc(s.event.budget) + '.' : ''}</p>`, 'match');
    } else if (s.drawn) {
      html += card('<p>Names have been drawn, but you were added after the draw. Please contact the host.</p>');
    } else {
      const left = Math.max(0, s.limit - s.count);
      html += card(left
        ? `<h2>You're in! 🎉</h2><p class="muted">Waiting for ${left} more ${left === 1 ? 'person' : 'people'}. Names are drawn automatically once everyone has joined. Come back here to see who you got.</p>`
        : `<h2>Everyone's in! 🎉</h2><p class="muted">The host will draw names soon. Come back here to see who you got.</p>`);
    }

    html += card(`
      <h2>Your wishlist</h2>
      <form id="wish" class="stack">
        <textarea name="wish" maxlength="2000" rows="5" placeholder="Things you'd love, sizes, favourite colours… Paste product links too.">${esc(me.wish)}</textarea>
        <div class="row between"><span class="hint">Your Secret Santa will see this.</span><button class="btn">Save</button></div>
      </form>`);

    html += card(`
      <h2>Who's in</h2>
      <ul class="list">${s.people.map(p => `
        <li>
          <div class="who"><span class="emo">${esc(p.emoji)}</span><span><strong>${esc(p.name)}</strong>${p.id === me.id ? '<span class="you">you</span>' : ''}<br><a href="mailto:${esc(p.email)}">${esc(p.email)}</a></span></div>
          ${p.wish ? `<details><summary>Wishlist</summary><div class="wish">${linkify(p.wish)}</div></details>` : ''}
        </li>`).join('')}</ul>`);
    return html;
  }

  function render() {
    renderHero(state.event);
    main.innerHTML = statusCard() + (state.me ? memberCards() : authCard());
    bind();
    schedulePoll();
  }

  function bind() {
    main.querySelectorAll('[data-tab]').forEach(b => b.onclick = () => { tab = b.dataset.tab; render(); });

    main.querySelectorAll('[data-emoji]').forEach(b => b.onclick = () => {
      picked = b.dataset.emoji;
      main.querySelectorAll('[data-emoji]').forEach(x => x.setAttribute('aria-checked', String(x === b)));
    });

    const join = document.getElementById('join');
    if (join) join.onsubmit = e => {
      e.preventDefault();
      const f = join, err = document.getElementById('join-err');
      const name = f.elements.name.value.trim(), email = f.elements.email.value.trim().toLowerCase();
      let msg = '';
      if (!name) msg = 'Enter your name.';
      else if (state.people.some(p => p.name.toLowerCase() === name.toLowerCase())) msg = 'That name is already taken.';
      else if (!/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(email)) msg = 'Enter a valid email.';
      else if (!picked) msg = 'Pick an emoji.';
      else if (f.elements.pin.value.length < 4) msg = 'Passcode must be at least 4 characters.';
      err.textContent = msg;
      if (msg) return;
      busy(f.querySelector('button.primary'), async () => {
        try {
          const r = await api('register', { name, email, emoji: picked, pin: f.elements.pin.value, wish: f.elements.wish.value });
          setToken(r.token);
          toast('Welcome! 🎉');
          await load();
        } catch (ex) { err.textContent = ex.message; await load(true); }
      });
    };

    const signin = document.getElementById('signin');
    if (signin) signin.onsubmit = e => {
      e.preventDefault();
      const err = document.getElementById('signin-err');
      busy(signin.querySelector('button'), async () => {
        try {
          const r = await api('login', { email: signin.elements.email.value.trim(), pin: signin.elements.pin.value });
          setToken(r.token);
          await load();
        } catch (ex) { err.textContent = ex.message; }
      });
    };

    const out = document.getElementById('signout');
    if (out) out.onclick = () => busy(out, async () => {
      try { await api('logout', { token: getToken() }); } catch (e) { /* ignore */ }
      setToken(null); tab = 'signin'; await load();
    });

    const wish = document.getElementById('wish');
    if (wish) {
      wish.elements.wish.oninput = () => { wish.dataset.dirty = '1'; };
      wish.onsubmit = e => {
        e.preventDefault();
        busy(wish.querySelector('button'), async () => {
          const r = await api('updateWish', { token: getToken(), wish: wish.elements.wish.value });
          state.me.wish = r.wish;
          const mine = state.people.find(p => p.id === state.me.id);
          if (mine) mine.wish = r.wish;
          delete wish.dataset.dirty;
          toast('Wishlist saved');
        });
      };
    }
  }

  /* while waiting for the draw, check every 45s and refresh if something changed */
  function schedulePoll() {
    clearInterval(pollTimer);
    if (!state || !state.me || state.drawn) return;
    pollTimer = setInterval(async () => {
      if (document.hidden || location.hash === '#host') return;
      try {
        const next = await api('state', { token: getToken() });
        const changed = next.drawn !== state.drawn || next.count !== state.count;
        const editing = document.querySelector('#wish[data-dirty]');
        if (changed && !editing) { state = next; render(); }
      } catch (e) { /* ignore */ }
    }, 45000);
  }

  async function load(quiet) {
    if (!quiet) main.innerHTML = card('<p class="muted">Loading…</p>');
    try {
      state = await api('state', { token: getToken() });
      if (state.tokenInvalid) setToken(null);
      render();
    } catch (e) {
      main.innerHTML = card(`<p class="error">${esc(e.message)}</p><p class="muted small-text">Check your connection and try again.</p><button class="btn" id="retry">Try again</button>`);
      document.getElementById('retry').onclick = () => load();
    }
  }

  /* ---------- host ---------- */

  function hostLogin(msg) {
    clearInterval(pollTimer);
    main.innerHTML = card(`
      <h2>Host sign in</h2>
      <form id="host" class="stack">
        <label>Host password<input name="pw" type="password" autocomplete="current-password" required></label>
        <p class="error">${esc(msg || '')}</p>
        <div class="row"><button class="btn primary">Open host panel</button><a class="btn ghost" href="#">Cancel</a></div>
      </form>`);
    const f = document.getElementById('host');
    f.elements.pw.focus();
    f.onsubmit = e => {
      e.preventDefault();
      busy(f.querySelector('button'), () => openHost(f.elements.pw.value));
    };
  }

  async function openHost(key) {
    try {
      const r = await api('adminUi', { adminKey: key });
      sessionStorage.setItem(HOST_KEY, key);
      const ctx = {
        api: (action, data) => api(action, Object.assign({ adminKey: key }, data || {})),
        root: main, esc, linkify, toast, EMOJIS, renderHero,
        siteUrl: location.href.split('#')[0],
        exit() { sessionStorage.removeItem(HOST_KEY); location.hash = ''; }
      };
      new Function('ctx', r.src)(ctx);
    } catch (e) {
      sessionStorage.removeItem(HOST_KEY);
      hostLogin(e.message);
    }
  }

  function route() {
    if (!API) {
      main.innerHTML = card('<h2>Almost ready</h2><p class="muted">The host still needs to connect this page to its backend (config.js).</p>');
      return;
    }
    if (location.hash === '#host') {
      const key = sessionStorage.getItem(HOST_KEY);
      if (key) { main.innerHTML = card('<p class="muted">Loading…</p>'); openHost(key); }
      else hostLogin();
    } else {
      load();
    }
  }

  window.addEventListener('hashchange', route);
  route();
})();
