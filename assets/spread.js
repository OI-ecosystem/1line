/* spread.js v1.0 | Updated: 30 Dec 2026 | New: share strip, report footer line and anonymous counts (GoatCounter, no cookies) | Previous: none
   Loaded in <head> (not deferred) so it is ready before any tool asks the server for a result.
   Never reads, stores or sends anything the visitor typed. Counts carry a page name only. ES5 only. */
(function () {
  'use strict';
  var W = window, D = document;
  if (W.__spread) { return; }
  W.__spread = true;

  /* ---------- which page is this ---------- */
  function pageSlug() {
    var p = (location.pathname || '/').replace(/^\/+|\/+$/g, '');
    var m = p.match(/^blog\/([a-z0-9-]+)$/i);
    if (m) { return m[1]; }
    m = p.match(/^([a-z0-9-]+)_folder\.html$/i);
    if (m) { return m[1].toLowerCase(); }
    m = p.match(/^([a-z0-9-]+)(?:\/index\.html)?$/i);
    if (m) { return m[1].toLowerCase(); }
    return p ? p.split('/')[0].toLowerCase() : 'home';
  }
  var SLUG = pageSlug();

  function param(name) {
    var m = location.search.match(new RegExp('[?&]' + name + '=([^&#]*)'));
    return m ? decodeURIComponent(m[1].replace(/\+/g, ' ')) : '';
  }
  function clean(v) { return String(v || '').toLowerCase().replace(/[^a-z0-9-]/g, '').slice(0, 60); }

  /* ---------- counts (queued until GoatCounter has loaded) ---------- */
  var queue = [], tries = 0;
  function flush() {
    var gc = W.goatcounter;
    if (!gc || typeof gc.count !== 'function') {
      if (tries++ < 60) { setTimeout(flush, 500); }
      return;
    }
    while (queue.length) {
      var e = queue.shift();
      try { gc.count({ path: e, title: e, event: true }); } catch (x) {}
    }
  }
  function count(kind, name) {
    queue.push('lifekit-' + kind + '/' + clean(name || SLUG));
    if (queue.length === 1) { tries = 0; setTimeout(flush, 0); }
  }

  /* a visit that arrived from a shared link: counted once, on arrival */
  if (param('ref') === 'share' || param('share') === '1') {
    count('share-arrival', param('from') || SLUG);
  }

  /* ---------- results and purchases: watch the tool's own server calls ---------- */
  var lastOutput = 0, paidOrders = {};
  if (typeof W.fetch === 'function') {
    var realFetch = W.fetch;
    W.fetch = function (input, init) {
      var p = realFetch.apply(this, arguments);
      try {
        var url = typeof input === 'string' ? input : (input && input.url) || '';
        if (/\/api\/ai(?:-paid|-search)?(?:[?#]|$)/.test(url)) {
          var body = null;
          try { body = init && typeof init.body === 'string' ? JSON.parse(init.body) : null; } catch (x) {}
          p.then(function (r) { if (r && r.ok) { gotResult(url, body); } }, function () {});
        }
      } catch (x) {}
      return p;
    };
  }
  function gotResult(url, body) {
    var mod = clean(body && body.module) || SLUG;
    var now = new Date().getTime();
    if (now - lastOutput > 30000) { count('output', mod); }
    lastOutput = now;
    /* a confirmed purchase: the server accepted a real order (owner test runs are not counted) */
    if (body && body.order && !body.owner && !/\/api\/ai(?:[?#]|$)/.test(url)) {
      var k = 'spread_paid_' + clean(body.order);
      var seen = !!paidOrders[k];
      try { seen = seen || !!sessionStorage.getItem(k); } catch (x) {}
      if (!seen) {
        paidOrders[k] = 1;
        try { sessionStorage.setItem(k, '1'); } catch (x) {}
        count('purchase', mod);
      }
    }
    setTimeout(addMadeWith, 1500);
  }

  /* ---------- small line under an on-screen report (never inside it, so it is never copied or sent) ---------- */
  function addMadeWith() {
    var ids = ['output-section', 'output', 'full-output', 'premium-output', 'view-results'];
    for (var i = 0; i < ids.length; i++) {
      var el = D.getElementById(ids[i]);
      if (el && el.offsetParent !== null && el.offsetHeight > 0) {
        var next = el.nextElementSibling;
        if (next && next.className === 'spread-made') { return; }
        var m = D.createElement('p');
        m.className = 'spread-made';
        m.innerHTML = 'Made with 1LINE, <a href="https://lifekit333.com/">lifekit333.com</a>';
        el.parentNode.insertBefore(m, el.nextSibling);
        return;
      }
    }
  }

  /* ---------- share strip ---------- */
  function shareUrl(from) {
    var c = D.querySelector('link[rel="canonical"]');
    var base = (c && c.href) || (location.protocol + '//' + location.host + location.pathname);
    base = base.split('#')[0].split('?')[0];
    var ref = param('ref');
    if (/^p-[a-z0-9_-]+$/i.test(ref)) {
      return base + '?ref=' + encodeURIComponent(ref) + '&share=1&from=' + encodeURIComponent(from);
    }
    return base + '?ref=share&from=' + encodeURIComponent(from);
  }
  function copy(text, done) {
    function fallback() {
      var t = D.createElement('textarea');
      t.value = text; t.setAttribute('readonly', ''); t.style.position = 'fixed'; t.style.opacity = '0';
      D.body.appendChild(t); t.select();
      var ok = false;
      try { ok = D.execCommand('copy'); } catch (x) {}
      D.body.removeChild(t); done(ok);
    }
    if (navigator.clipboard && navigator.clipboard.writeText) {
      navigator.clipboard.writeText(text).then(function () { done(true); }, fallback);
    } else { fallback(); }
  }
  var CSS = '.spread-strip{max-width:720px;margin:40px auto;padding:22px 24px;border:1px solid rgba(26,25,22,.14);border-radius:14px;background:#fff;text-align:center;font-family:inherit;color:#1A1916;box-sizing:border-box}' +
    '.spread-strip p{margin:0 0 14px;font-size:17px;line-height:1.45}' +
    '.spread-strip .sp-b{display:inline-block;margin:4px 5px;padding:11px 20px;border-radius:999px;border:1.5px solid #1A1916;background:#fff;color:#1A1916;font:inherit;font-size:15px;font-weight:500;cursor:pointer;line-height:1.2}' +
    '.spread-strip .sp-b.sp-main{background:#1A1916;color:#fff}' +
    '.spread-strip .sp-done{display:block;min-height:18px;margin-top:8px;font-size:13px;color:#6B6862}' +
    '.spread-made{margin:14px 0 0;text-align:center;font-size:13px;color:#8A867C}.spread-made a{color:inherit}' +
    '@media(max-width:560px){.spread-strip{margin:32px 16px}}';
  function buildStrips() {
    var slots = D.querySelectorAll('[data-spread="share"]');
    if (!slots.length) { return; }
    var st = D.createElement('style'); st.textContent = CSS; D.head.appendChild(st);
    for (var i = 0; i < slots.length; i++) { fill(slots[i]); }
  }
  function fill(slot) {
    var from = clean(slot.getAttribute('data-from')) || SLUG;
    var line = slot.getAttribute('data-line') || 'Send this to someone dealing with the same thing';
    var url = shareUrl(from);
    slot.className = 'spread-strip';
    slot.innerHTML = '<p></p><span class="sp-btns"></span><span class="sp-done" aria-live="polite"></span>';
    slot.getElementsByTagName('p')[0].textContent = line;
    var btns = slot.querySelector('.sp-btns'), msg = slot.querySelector('.sp-done');
    if (navigator.share) {
      var s = D.createElement('button');
      s.type = 'button'; s.className = 'sp-b sp-main'; s.textContent = 'Share';
      s.onclick = function () {
        count('share', from);
        navigator.share({ title: D.title, url: url }).then(function () {}, function () {});
      };
      btns.appendChild(s);
    }
    var c = D.createElement('button');
    c.type = 'button'; c.className = navigator.share ? 'sp-b' : 'sp-b sp-main'; c.textContent = 'Copy link';
    c.onclick = function () {
      count('share', from);
      copy(url, function (ok) { msg.textContent = ok ? 'Link copied.' : 'Copy this link: ' + url; });
    };
    btns.appendChild(c);
  }
  if (D.readyState === 'loading') { D.addEventListener('DOMContentLoaded', buildStrips); } else { buildStrips(); }
})();
