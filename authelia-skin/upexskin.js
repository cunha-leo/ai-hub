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
  var MOON = '<svg viewBox="0 0 24 24" width="12" height="12" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M20 14.5A8.5 8.5 0 0 1 9.5 4a8.5 8.5 0 1 0 10.5 10.5z"/></svg>';
  var SUN = '<svg viewBox="0 0 24 24" width="12" height="12" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" aria-hidden="true"><circle cx="12" cy="12" r="4"/><path d="M12 2.5v2.2M12 19.3v2.2M2.5 12h2.2M19.3 12h2.2M5.3 5.3l1.6 1.6M17.1 17.1l1.6 1.6M18.7 5.3l-1.6 1.6M6.9 17.1l-1.6 1.6"/></svg>';
  var btn = null;
  function refreshIcon() {
    if (!btn) return;
    var light = current() === 'light';
    btn.setAttribute('aria-pressed', light ? 'true' : 'false');
    btn.setAttribute('aria-label', light ? 'Mudar para tema escuro' : 'Mudar para tema claro');
    btn.title = 'Tema ' + (light ? 'claro' : 'escuro') + ' - clique para alternar';
  }
  function place() {
    if (!btn) return;
    var lang = document.getElementById('language-button');
    var r = lang ? lang.getBoundingClientRect() : null;
    if (r && r.width > 0) {
      btn.style.top = Math.round(r.top + (r.height - 26) / 2) + 'px';
      btn.style.left = Math.max(8, Math.round(r.left - 56)) + 'px';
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
    btn.innerHTML = '<span class="utt-ic utt-moon">' + MOON + '</span><span class="utt-ic utt-sun">' + SUN + '</span><span class="utt-knob"><span class="utt-km">' + MOON + '</span><span class="utt-ks">' + SUN + '</span></span>';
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
