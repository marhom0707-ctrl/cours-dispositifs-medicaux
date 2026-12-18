/* Cours Dispositifs Médicaux : comportement du site (aucune dépendance).
   Thème clair/sombre, tiroir de navigation, menu Domaines, recherche (palette), sommaire actif, barre de progression. */
(function () {
  'use strict';
  var doc = document, root = doc.documentElement;
  function $(s, c) { return (c || doc).querySelector(s); }
  function $$(s, c) { return Array.prototype.slice.call((c || doc).querySelectorAll(s)); }
  function on(el, ev, fn, opt) { if (el) el.addEventListener(ev, fn, opt); }

  // ---- thème ------------------------------------------------------------
  $$('[data-theme-toggle]').forEach(function (b) {
    on(b, 'click', function () {
      var next = root.getAttribute('data-theme') === 'dark' ? 'light' : 'dark';
      root.setAttribute('data-theme', next);
      try { localStorage.setItem('dm-theme', next); } catch (e) {}
    });
  });

  // ---- tiroir de navigation (arbre des cours) -------------------------------
  var tree = $('#tree'), scrim = null, lastFocus = null;
  function openTree() {
    if (!tree) return;
    lastFocus = doc.activeElement;
    tree.classList.add('open');
    scrim = doc.createElement('div'); scrim.className = 'scrim';
    on(scrim, 'click', closeTree);
    doc.body.appendChild(scrim);
    doc.body.classList.add('no-scroll');
    var cur = $('[aria-current="page"]', tree);
    if (cur) cur.scrollIntoView({ block: 'center' });
    var first = $('a, button, summary', tree); if (first) first.focus();
  }
  function closeTree() {
    if (!tree) return;
    tree.classList.remove('open');
    if (scrim) { scrim.remove(); scrim = null; }
    doc.body.classList.remove('no-scroll');
    if (lastFocus && lastFocus.focus) lastFocus.focus();
  }
  $$('[data-open-tree]').forEach(function (b) { on(b, 'click', openTree); });
  $$('[data-close-tree]').forEach(function (b) { on(b, 'click', closeTree); });
  if (tree) on(tree, 'click', function (e) { if (e.target.closest('a') && tree.classList.contains('open')) closeTree(); });

  // ---- menu « Domaines » ----------------------------------------------------
  var megaBtn = $('[data-mega]'), mega = $('#mega');
  function setMega(open) {
    if (!megaBtn || !mega) return;
    mega.hidden = !open; megaBtn.setAttribute('aria-expanded', open ? 'true' : 'false');
  }
  on(megaBtn, 'click', function (e) { e.stopPropagation(); setMega(mega.hidden); });
  on(doc, 'click', function (e) { if (mega && !mega.hidden && !e.target.closest('#mega')) setMega(false); });

  // ---- recherche --------------------------------------------------------------
  var dlg = $('#search'), q = $('#q'), res = $('#sr'), data = null, loading = false, waiting = [], opener = null;
  function fold(s) { return s.normalize('NFD').replace(/[̀-ͯ]/g, '').toLowerCase(); }
  function esc(s) { return s.replace(/[&<>"]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]; }); }
  function load(cb) {
    if (data) return cb();
    waiting.push(cb);
    if (loading) return;
    loading = true;
    var s = doc.createElement('script');
    s.src = 'assets/search-index.js';
    s.onload = function () {
      var d = window.__SEARCH__ || { courses: [], sections: [], groups: [] };
      d.courses.forEach(function (c) { c.ft = fold(c.t + ' ' + c.s); c.f = fold(c.t + ' ' + c.s + ' ' + c.m + ' ' + c.gn); });
      d.sections.forEach(function (x) { x.f = fold(x.x); x.ft = fold(x.t); });
      data = d; loading = false;
      var todo = waiting; waiting = []; todo.forEach(function (f) { f(); });
    };
    s.onerror = function () { loading = false; waiting = []; res.innerHTML = '<p class="empty">La recherche n’a pas pu être chargée.</p>'; };
    doc.head.appendChild(s);
  }
  function openSearch() {
    if (!dlg) return;
    closeTree(); setMega(false);
    opener = doc.activeElement;
    dlg.hidden = false; doc.body.classList.add('no-scroll');
    q.value = ''; q.focus();
    load(render);
  }
  function closeSearch() {
    if (!dlg || dlg.hidden) return;
    dlg.hidden = true; doc.body.classList.remove('no-scroll');
    if (opener && opener.focus) opener.focus();
  }
  $$('[data-search]').forEach(function (b) { on(b, 'click', openSearch); });
  on(dlg, 'mousedown', function (e) { if (e.target === dlg) closeSearch(); });
  on(res, 'click', function (e) { if (e.target.closest('a')) closeSearch(); });

  function tokens() { return fold(q.value.trim()).split(/\s+/).filter(function (t) { return t.length > 0; }); }
  function snippet(x, toks) {
    var f = x.f, p = -1, i;
    for (i = 0; i < toks.length; i++) { var k = f.indexOf(toks[i]); if (k >= 0 && (p < 0 || k < p)) p = k; }
    if (p < 0) p = 0;
    var a = Math.max(0, p - 50), b = Math.min(x.x.length, p + 110);
    var win = x.x.slice(a, b), fw = f.slice(a, b), marks = [];
    toks.forEach(function (t) { var k = fw.indexOf(t); while (k >= 0) { marks.push([k, k + t.length]); k = fw.indexOf(t, k + t.length); } });
    marks.sort(function (m, n) { return m[0] - n[0]; });
    var out = '', pos = 0;
    marks.forEach(function (m) { if (m[0] < pos) return; out += esc(win.slice(pos, m[0])) + '<mark>' + esc(win.slice(m[0], m[1])) + '</mark>'; pos = m[1]; });
    out += esc(win.slice(pos));
    return (a ? '…' : '') + out + (b < x.x.length ? '…' : '');
  }
  function render() {
    if (!data) return;
    var toks = tokens(), html = '';
    if (!toks.length) {
      html = '<h3>Domaines</h3><ul>' + data.groups.map(function (g) {
        return '<li><a class="g-' + g.id + '" href="' + g.href + '"><b><i></i>' + esc(g.name) + '</b><span>' + g.n + ' cours</span></a></li>';
      }).join('') + '</ul><h3>Idées de recherche</h3><ul>' +
        ['LPP', 'IUD', 'matériovigilance', 'classe III', 'stérilisation'].map(function (w) {
          return '<li><a href="#" data-q="' + w + '"><b>' + w + '</b></a></li>';
        }).join('') + '</ul>';
      res.innerHTML = html; return;
    }
    var cs = [];
    data.courses.forEach(function (c) {
      var s = 0, ok = toks.every(function (t) { if (c.ft.indexOf(t) >= 0) { s += 10; return true; } if (c.f.indexOf(t) >= 0) { s += 3; return true; } return false; });
      if (ok) cs.push({ c: c, s: s });
    });
    cs.sort(function (a, b) { return b.s - a.s; });
    var ss = [];
    data.sections.forEach(function (x) {
      var s = 0, ok = toks.every(function (t) {
        var n = x.f.split(t).length - 1; if (!n) return false;
        s += Math.min(n, 8) + (x.ft.indexOf(t) >= 0 ? 6 : 0); return true;
      });
      if (ok) ss.push({ x: x, s: s });
    });
    ss.sort(function (a, b) { return b.s - a.s; });
    if (cs.length) {
      html += '<h3>Cours</h3><ul>' + cs.slice(0, 6).map(function (r) {
        return '<li><a class="g-' + r.c.g + '" href="' + r.c.p + '.html"><b><i></i>' + esc(r.c.t) + '</b><span>' + esc(r.c.gn) + ' · ' + esc(r.c.s) + '</span></a></li>';
      }).join('') + '</ul>';
    }
    if (ss.length) {
      html += '<h3>Passages (' + ss.length + ')</h3><ul>' + ss.slice(0, 10).map(function (r) {
        return '<li><a class="g-' + r.x.g + '" href="' + r.x.p + '.html#' + r.x.id + '"><b><i></i>' + esc(r.x.c) + ' › ' + esc(r.x.t) + '</b><span>' + snippet(r.x, toks) + '</span></a></li>';
      }).join('') + '</ul>';
    }
    if (!html) html = '<p class="empty">Aucun résultat pour « ' + esc(q.value.trim()) + ' ». Essaie un mot plus court ou sans accent.</p>';
    res.innerHTML = html;
    var first = $('a', res); if (first) first.classList.add('act');
  }
  on(q, 'input', function () { load(render); });
  on(res, 'click', function (e) {
    var w = e.target.closest('[data-q]');
    if (w) { e.preventDefault(); e.stopPropagation(); q.value = w.getAttribute('data-q'); q.focus(); render(); }
  });
  function move(d) {
    var links = $$('a', res); if (!links.length) return;
    var i = links.findIndex(function (a) { return a.classList.contains('act'); });
    if (i >= 0) links[i].classList.remove('act');
    i = (i + d + links.length) % links.length;
    links[i].classList.add('act'); links[i].scrollIntoView({ block: 'nearest' });
  }
  on(q, 'keydown', function (e) {
    if (e.key === 'ArrowDown') { e.preventDefault(); move(1); }
    else if (e.key === 'ArrowUp') { e.preventDefault(); move(-1); }
    else if (e.key === 'Enter') { var a = $('a.act', res) || $('a', res); if (a && a.getAttribute('data-q') === null) { e.preventDefault(); a.click(); } }
  });
  on(doc, 'keydown', function (e) {
    var typing = /^(input|textarea|select)$/i.test(e.target.tagName) || e.target.isContentEditable;
    if (e.key === 'Escape') { if (dlg && !dlg.hidden) closeSearch(); else if (mega && !mega.hidden) setMega(false); else if (tree && tree.classList.contains('open')) closeTree(); }
    else if ((e.key === '/' && !typing && !e.ctrlKey && !e.metaKey) || ((e.ctrlKey || e.metaKey) && (e.key === 'k' || e.key === 'K'))) { e.preventDefault(); openSearch(); }
  });

  // ---- sommaire actif et progression de lecture ----------------------------------
  var secs = $$('.prose .sec'), links = $$('.toc a, .toc-inline a'), bar = $('.progress'), top = $('.totop');
  function onScroll() {
    var y = window.pageYOffset, h = doc.documentElement.scrollHeight - window.innerHeight;
    if (bar) bar.style.width = (h > 0 ? Math.min(100, y / h * 100) : 0) + '%';
    if (top) top.hidden = y < 900;
    if (secs.length) {
      var cur = secs[0];
      for (var i = 0; i < secs.length; i++) { if (secs[i].getBoundingClientRect().top < 140) cur = secs[i]; }
      links.forEach(function (a) { a.classList.toggle('on', a.getAttribute('href') === '#' + cur.id); });
    }
  }
  var ticking = false;
  on(window, 'scroll', function () { if (ticking) return; ticking = true; requestAnimationFrame(function () { ticking = false; onScroll(); }); }, { passive: true });
  on(top, 'click', function () { window.scrollTo({ top: 0 }); });
  onScroll();

  // ---- blocs repliés : ouvrir celui qui contient l'ancre ---------------------------------
  function openTarget() {
    var h = decodeURIComponent(location.hash.replace(/^#/, '')); if (!h) return;
    var t = doc.getElementById(h); if (!t) return;
    var d = t.closest('details');
    if (d && !d.open) { d.open = true; t.scrollIntoView(); }
  }
  on(window, 'hashchange', openTarget); openTarget();

  // ---- filtres par domaine (Comparer, Schémas) ----------------------------------------------
  $$('.chips[data-filter]').forEach(function (bar) {
    var items = $$(bar.getAttribute('data-filter'));
    $$('.chip', bar).forEach(function (chip) {
      on(chip, 'click', function () {
        var g = chip.getAttribute('data-g');
        $$('.chip', bar).forEach(function (c) { c.setAttribute('aria-pressed', c === chip ? 'true' : 'false'); });
        items.forEach(function (it) {
          var show = g === 'all' || it.getAttribute('data-group') === g;
          it.hidden = !show;
          if (it.tagName === 'DETAILS' && g !== 'all') it.open = show;
        });
      });
    });
  });
})();
