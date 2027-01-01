/* Playbook — shared site behavior (vanilla JS, progressive enhancement). */
(function () {
  'use strict';
  document.documentElement.classList.add('js');
  var CFG = window.PB_CONFIG || {};

  /* ---------- Analytics (GA4, deferred, non-PII events only) ---------- */
  window.dataLayer = window.dataLayer || [];
  window.gtag = window.gtag || function () { window.dataLayer.push(arguments); };
  var isProd = /(^|\.)playbookgroup\.net$/.test(location.hostname);
  if (CFG.ga4 && isProd) {
    window.addEventListener('load', function () {
      var s = document.createElement('script');
      s.async = true; s.src = 'https://www.googletagmanager.com/gtag/js?id=' + CFG.ga4;
      document.head.appendChild(s);
      gtag('consent','default',{analytics_storage:'denied',ad_storage:'denied',ad_user_data:'denied',ad_personalization:'denied',region:['GB','CH','IS','LI','NO','AT','BE','BG','HR','CY','CZ','DK','EE','FI','FR','DE','GR','HU','IE','IT','LV','LT','LU','MT','NL','PL','PT','RO','SK','SI','ES','SE']});gtag('consent','default',{analytics_storage:'granted',ad_storage:'denied',ad_user_data:'denied',ad_personalization:'denied'}); gtag('js', new Date()); gtag('config', CFG.ga4);
    });
  }
  window.PB = window.PB || {};
  PB.track = function (name, params) { try { gtag('event', name, params || {}); } catch (e) {} };

  /* ---------- Diagnosis tabs (home) ---------- */
  document.querySelectorAll('[data-diag]').forEach(function (root) {
    var tabs = root.querySelectorAll('[role="tab"]');
    var panels = root.querySelectorAll('[role="tabpanel"]');
    var art = root.querySelectorAll('[data-art]');
    function select(i, focus) {
      tabs.forEach(function (t, j) {
        t.setAttribute('aria-selected', j === i ? 'true' : 'false');
        t.tabIndex = j === i ? 0 : -1;
        panels[j].hidden = j !== i;
        if (art[j]) art[j].hidden = j !== i;
      });
      if (focus) tabs[i].focus();
    }
    tabs.forEach(function (t, i) {
      t.addEventListener('click', function () { select(i); });
      t.addEventListener('keydown', function (e) {
        if (e.key === 'ArrowRight' || e.key === 'ArrowDown') { e.preventDefault(); select((i + 1) % tabs.length, true); }
        if (e.key === 'ArrowLeft' || e.key === 'ArrowUp') { e.preventDefault(); select((i - 1 + tabs.length) % tabs.length, true); }
      });
    });
    select(0);
  });

  /* ---------- Results filter ---------- */
  var filters = document.querySelectorAll('[data-filter]');
  if (filters.length) {
    var cases = document.querySelectorAll('[data-k]');
    filters.forEach(function (f) {
      f.addEventListener('click', function () {
        var k = f.getAttribute('data-filter');
        filters.forEach(function (g) { g.setAttribute('aria-pressed', g === f ? 'true' : 'false'); });
        cases.forEach(function (c) {
          var show = k === '0' || (' ' + c.getAttribute('data-k') + ' ').indexOf(' ' + k + ' ') > -1;
          c.classList.toggle('is-hidden', !show);
        });
        var status = document.getElementById('filter-status');
        var n = document.querySelectorAll('[data-k]:not(.is-hidden)').length;
        if (status) status.textContent = 'Showing ' + n + (n === 1 ? ' story' : ' stories');
      });
    });
  }

  /* ---------- Lead submission ---------- */
  function utms() {
    var p = new URLSearchParams(location.search), o = {};
    ['utm_source', 'utm_medium', 'utm_campaign', 'utm_term', 'utm_content'].forEach(function (k) {
      var v = p.get(k) || sessionStorageGet('pb_' + k);
      if (p.get(k)) sessionStorageSet('pb_' + k, p.get(k));
      if (v) o[k] = v;
    });
    return o;
  }
  function sessionStorageGet(k) { try { return sessionStorage.getItem(k); } catch (e) { return null; } }
  function sessionStorageSet(k, v) { try { sessionStorage.setItem(k, v); } catch (e) {} }
  utms();

  PB.submitLead = function (payload, msgEl, btn) {
    payload = payload || {};
    if (!payload.name) payload.name = String(payload.email || '').split('@')[0]; // the lead sheet needs a name; tool forms leave it optional
    payload.agency = 'Playbook Group';
    payload.source_url = location.href.split('#')[0];
    payload.utm = utms();
    payload.submitted_at = new Date().toISOString();
    function say(t, ok) { if (msgEl) { msgEl.textContent = t; msgEl.style.color = ok ? '' : '#FF6FA3'; } }
    if (!CFG.leadEndpoint) {
      var body = Object.keys(payload).filter(function (k) { return typeof payload[k] !== 'object'; })
        .map(function (k) { return k + ': ' + payload[k]; }).join('\n');
      if (payload.results) body += '\n\nResults:\n' + JSON.stringify(payload.results, null, 2);
      location.href = 'mailto:' + CFG.fallbackEmail + '?subject=' + encodeURIComponent('Playbook enquiry' + (payload.tool_id ? ' — ' + payload.tool_id : '')) + '&body=' + encodeURIComponent(body);
      say('Opening your email app to send this to ' + CFG.fallbackEmail + '.', true);
      return Promise.resolve(true);
    }
    if (btn) btn.disabled = true;
    say('Sending…', true);
    return fetch(CFG.leadEndpoint, { method: 'POST', headers: { 'Content-Type': 'text/plain;charset=utf-8' }, body: JSON.stringify(payload) })
      .then(function (r) { return r.json().catch(function () { return { ok: r.ok }; }); })
      .then(function (j) {
        if (j && j.ok) { say('Thanks — we’ve got it. Expect a reply within one business day.', true); PB.track('generate_lead', { tool_id: payload.tool_id || 'contact' }); return true; }
        throw new Error((j && j.error) || 'Request failed');
      })
      .catch(function () { say('Something went wrong sending that. Please email ' + CFG.fallbackEmail + ' and we’ll pick it up.', false); if (btn) btn.disabled = false; return false; });
  };

  PB.readForm = function (form) {
    var o = {};
    new FormData(form).forEach(function (v, k) { o[k] = typeof v === 'string' ? v.trim() : v; });
    return o;
  };
  PB.validEmail = function (v) { return /^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/.test(v || ''); };

  /* ---------- Contact form ---------- */
  var cf = document.getElementById('contact-form');
  if (cf) {
    cf.addEventListener('submit', function (e) {
      e.preventDefault();
      var d = PB.readForm(cf), msg = cf.querySelector('.formmsg');
      if (d.company_website_hp) return; // honeypot
      if (!d.name || !PB.validEmail(d.email)) { msg.textContent = 'Please add your name and a valid business email.'; msg.style.color = '#C0134F'; return; }
      if (!d.consent_contact) { msg.textContent = 'Please confirm we can contact you about this enquiry.'; msg.style.color = '#C0134F'; return; }
      delete d.company_website_hp;
      d.form_id = 'contact';
      PB.submitLead(d, msg, cf.querySelector('button[type=submit]')).then(function (ok) { if (ok && CFG.leadEndpoint) cf.reset(); });
    });
  }
})();
