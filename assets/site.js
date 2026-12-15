// Gallery header controls: the Sim Insights button and the dark/light switch.
// Each page sets <html data-theme> in its <head> before drawing, so there is no flash.
(function () {
  const root = new URL("..", document.currentScript.src); // the site root, from assets/site.js
  const row = document.querySelector(".header-row");
  if (!row) return;

  const box = document.createElement("div");
  box.className = "head-actions";
  box.innerHTML = `
    <a class="head-btn insights" href="${new URL("insights/", root).href}" target="_blank" rel="noopener" title="Open Sim Insights (password needed)">
      <svg viewBox="0 0 24 24" aria-hidden="true"><path d="M4 20V10M10 20V4M16 20v-7M22 20H2"/></svg>Sim Insights
    </a>
    <button class="head-btn theme-btn" type="button">
      <svg class="sun" viewBox="0 0 24 24" aria-hidden="true"><circle cx="12" cy="12" r="4.2"/><path d="M12 2.5v2.6M12 18.9v2.6M2.5 12h2.6M18.9 12h2.6M5.3 5.3l1.8 1.8M16.9 16.9l1.8 1.8M5.3 18.7l1.8-1.8M16.9 7.1l1.8-1.8"/></svg>
      <svg class="moon" viewBox="0 0 24 24" aria-hidden="true"><path d="M20 14.6A8.2 8.2 0 0 1 9.4 4a8.2 8.2 0 1 0 10.6 10.6z"/></svg>
    </button>`;
  row.appendChild(box);

  const btn = box.querySelector(".theme-btn");
  const label = () => {
    const light = document.documentElement.dataset.theme === "light";
    btn.title = light ? "Switch to dark mode" : "Switch to light mode";
    btn.setAttribute("aria-label", btn.title);
  };
  btn.addEventListener("click", () => {
    const next = document.documentElement.dataset.theme === "light" ? "dark" : "light";
    document.documentElement.dataset.theme = next;
    try { localStorage.setItem("lof-theme", next); } catch (e) {}
    label();
  });
  label();
})();
