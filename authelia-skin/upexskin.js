/* UpexFlow skin: tema escuro por padrao + botao sol/lua para trocar (escolha lembrada no navegador).
   Se este script falhar, o Authelia continua funcionando normalmente. */
(function () {
  'use strict';
  var KEY = 'upex-theme';
  function current() {
    try { return localStorage.getItem(KEY) === 'light' ? 'light' : 'dark'; } catch (e) { return 'dark'; }
  }
  function apply() {
    var t = current();
    [document.documentElement, document.body].forEach(function (el) {
      if (el && el.getAttribute('data-theme') !== t) el.setAttribute('data-theme', t);
    });
    refreshIcon();
  }
  var SUN = '<svg viewBox="0 0 24 24" width="20" height="20" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" aria-hidden="true"><circle cx="12" cy="12" r="4"/><path d="M12 2v2M12 20v2M4.9 4.9l1.4 1.4M17.7 17.7l1.4 1.4M2 12h2M20 12h2M4.9 19.1l1.4-1.4M17.7 6.3l1.4-1.4"/></svg>';
  var MOON = '<svg viewBox="0 0 24 24" width="20" height="20" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M21 12.8A9 9 0 1 1 11.2 3a7 7 0 0 0 9.8 9.8z"/></svg>';
  var btn = null;
  function refreshIcon() {
    if (!btn) return;
    var light = current() === 'light';
    btn.innerHTML = light ? MOON : SUN; /* mostra para onde vai trocar */
    btn.setAttribute('aria-label', light ? 'Mudar para tema escuro' : 'Mudar para tema claro');
    btn.title = btn.getAttribute('aria-label');
  }
  function place() {
    if (!btn) return;
    var lang = document.getElementById('language-button');
    var r = lang ? lang.getBoundingClientRect() : null;
    if (r && r.width > 0) {
      btn.style.top = Math.round(r.top + (r.height - 36) / 2) + 'px';
      btn.style.left = Math.max(8, Math.round(r.left - 44)) + 'px';
      btn.style.right = 'auto';
    } else {
      btn.style.top = '12px'; btn.style.right = '150px'; btn.style.left = 'auto';
    }
  }
  var queued = false;
  function schedule() {
    if (queued) return; queued = true;
    requestAnimationFrame(function () { queued = false; apply(); ensureButton(); place(); });
  }
  function ensureButton() {
    if (!document.body) return;
    if (btn && document.body.contains(btn)) return;
    btn = document.createElement('button');
    btn.type = 'button';
    btn.id = 'upex-theme-toggle';
    btn.addEventListener('click', function () {
      try { localStorage.setItem(KEY, current() === 'light' ? 'dark' : 'light'); } catch (e) {}
      apply();
    });
    document.body.appendChild(btn);
    refreshIcon();
  }
  apply();
  new MutationObserver(schedule).observe(document.documentElement, { attributes: true, attributeFilter: ['data-theme'], childList: true, subtree: true });
  window.addEventListener('resize', schedule);
  document.addEventListener('DOMContentLoaded', schedule);
  schedule();
})();
