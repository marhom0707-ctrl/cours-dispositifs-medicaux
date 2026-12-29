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
  // Le « cœur » (cours, titres, glossaire, synonymes) se charge à l'ouverture ; le texte intégral, par domaine, à la première frappe.
  var dlg = $('#search'), q = $('#q'), res = $('#sr'), sf = $('#sf'), core = null, coreLoading = false, waiting = [], opener = null;
  var gfilter = 'all', pending = 0, vocab = null, textState = {};
  function fold(s) { return s.normalize('NFD').replace(/[̀-ͯ]/g, '').toLowerCase(); }
  function esc(s) { return String(s).replace(/[&<>"]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]; }); }
  function reEsc(s) { return s.replace(/[.*+?^${}()|[\]\\]/g, '\\$&'); }
  function loadScript(src, ok, ko) {
    var el = doc.createElement('script'); el.src = src; el.onload = ok; el.onerror = ko; doc.head.appendChild(el);
  }
  // ancre d'une section, déduite de son titre (même règle que slug() dans build_site.py)
  function secId(p, t) { return p + '-' + t.normalize('NFKD').replace(/[^\x00-\x7f]/g, '').toLowerCase().replace(/[^a-z0-9]+/g, '-').replace(/^-|-$/g, ''); }
  function loadCore(cb) {
    if (core) return cb();
    waiting.push(cb);
    if (coreLoading) return;
    coreLoading = true;
    loadScript('assets/search-core.js', function () {
      var d = window.__SEARCH__;
      var gname = {}; d.groups.forEach(function (g) { gname[g.id] = g.name; });
      d.courses.forEach(function (c) { c.gn = gname[c.g]; c.tn = d.cats[c.k].name; });
      d.courses.forEach(function (c) { c.ft = fold(c.t + ' ' + c.s); c.f = fold(c.t + ' ' + c.s + ' ' + c.m + ' ' + c.gn + ' ' + c.tn); });
      d.cats.forEach(function (t) { t.f = fold(t.name + ' ' + t.sub); });
      var per = {};
      d.sections = d.sections.map(function (r) {
        if (typeof r[1] === 'number') r[1] = d.st[r[1]];
        var c = d.courses[r[0]], k = per[c.g] = (per[c.g] || 0) + 1;
        return { c: c, p: c.p, id: r[2] || secId(c.p, r[1]), t: r[1], g: c.g, k: k - 1, ft: fold(r[1]), f: '', x: '' };
      });
      d.bySecGroup = {}; d.sections.forEach(function (x) { (d.bySecGroup[x.g] = d.bySecGroup[x.g] || []).push(x); });
      d.gl.forEach(function (e) { e.f = fold(e.a + ' ' + e.l); e.fa = fold(e.a).split(' · '); });
      d.synr = d.syn.map(function (g) {
        return g.map(function (t) { var f = fold(t).trim(); return { t: f, re: new RegExp('(^|[^a-z0-9])' + reEsc(f) + '(?![a-z0-9])') }; }).filter(function (o) { return o.t.length > 1; });
      });
      core = d; coreLoading = false;
      var todo = waiting; waiting = []; todo.forEach(function (f) { f(); });
    }, function () { coreLoading = false; waiting = []; res.innerHTML = '<p class="empty">La recherche n’a pas pu être chargée.</p>'; });
  }
  function ensureText(g) {
    if (!core || textState[g]) return;
    textState[g] = 'loading'; pending++; setBusy();
    loadScript('assets/search-' + g + '.js', function () {
      var arr = (window.__ST || {})[g] || [], secs = core.bySecGroup[g] || [];
      secs.forEach(function (x) { x.x = arr[x.k] || ''; x.f = fold(x.x); });
      textState[g] = 'ready'; pending--; vocab = null; setBusy(); render();
    }, function () { textState[g] = 'error'; pending--; setBusy(); render(); });
  }
  function wantedGroups() { return gfilter === 'all' ? core.groups.map(function (g) { return g.id; }) : [gfilter]; }
  function setBusy() { if (dlg) dlg.setAttribute('aria-busy', pending ? 'true' : 'false'); }
  function openSearch() {
    if (!dlg) return;
    closeTree(); setMega(false);
    opener = doc.activeElement;
    dlg.hidden = false; doc.body.classList.add('no-scroll');
    q.value = ''; q.focus();
    loadCore(render);
  }
  function closeSearch() {
    if (!dlg || dlg.hidden) return;
    dlg.hidden = true; doc.body.classList.remove('no-scroll');
    if (opener && opener.focus) opener.focus();
  }
  $$('[data-search]').forEach(function (b) { on(b, 'click', openSearch); });
  on(dlg, 'mousedown', function (e) { if (e.target === dlg) closeSearch(); });
  on(res, 'click', function (e) { if (e.target.closest('a[href]:not([href="#"])')) closeSearch(); });
  on(sf, 'click', function (e) {
    var b = e.target.closest('.chip'); if (!b) return;
    gfilter = b.getAttribute('data-g');
    $$('.chip', sf).forEach(function (c) { c.setAttribute('aria-pressed', c === b ? 'true' : 'false'); });
    q.focus(); render();
    if (core && tokensOf(fold(q.value.trim())).length) wantedGroups().forEach(ensureText);
  });

  function tokensOf(f) { return f.split(/\s+/).filter(Boolean); }
  // Variantes de la requête par synonymes du glossaire : « dmi » <-> « dispositif médical implantable », « mdr » <-> « règlement 2017/745 »…
  function variants(qf) {
    var out = [qf];
    core.synr.forEach(function (g) {
      g.forEach(function (o) {
        if (!o.re.test(qf)) return;
        g.forEach(function (u) {
          if (u === o) return;
          var v = qf.replace(o.re, function (m, pre) { return pre + u.t; });
          if (out.indexOf(v) < 0 && out.length < 8) out.push(v);
        });
      });
    });
    return out;
  }
  // Correction des fautes de frappe : mot du vocabulaire le plus proche (distance d'édition 1, ou 2 pour les mots longs).
  function dist(a, b, max) {
    var la = a.length, lb = b.length; if (Math.abs(la - lb) > max) return max + 1;
    var prev2 = null, prev = [], cur, i, j, m;
    for (j = 0; j <= lb; j++) prev[j] = j;
    for (i = 1; i <= la; i++) {
      cur = [i]; m = i;
      for (j = 1; j <= lb; j++) {
        var c = a.charCodeAt(i - 1) === b.charCodeAt(j - 1) ? 0 : 1;
        var v = Math.min(prev[j] + 1, cur[j - 1] + 1, prev[j - 1] + c);
        if (i > 1 && j > 1 && a.charCodeAt(i - 1) === b.charCodeAt(j - 2) && a.charCodeAt(i - 2) === b.charCodeAt(j - 1)) v = Math.min(v, prev2[j - 2] + 1);
        cur[j] = v; if (v < m) m = v;
      }
      if (m > max) return max + 1;
      prev2 = prev; prev = cur;
    }
    return prev[lb];
  }
  function buildVocab() {
    if (vocab) return vocab;
    var cnt = {}, add = function (f) { (f.match(/[a-z0-9]{4,}/g) || []).forEach(function (w) { cnt[w] = (cnt[w] || 0) + 1; }); };
    core.courses.forEach(function (c) { add(c.f); });
    core.sections.forEach(function (x) { add(x.ft); if (x.f) add(x.f); });
    core.gl.forEach(function (e) { add(e.f); });
    vocab = Object.keys(cnt).map(function (w) { return [w, cnt[w]]; });
    return vocab;
  }
  function correct(qf) {
    var changed = false, v = buildVocab();
    var toks = tokensOf(qf).map(function (t) {
      if (t.length < 4) return t;
      if (v.some(function (e) { return e[0].indexOf(t) >= 0; })) return t;
      var max = t.length >= 8 ? 2 : 1, best = null, bd = 9;
      v.forEach(function (e) {
        var d = dist(t, e[0], max);
        if (d <= max && (d < bd || (d === bd && e[1] > best[1]))) { best = e; bd = d; }
      });
      if (best) { changed = true; return best[0]; }
      return t;
    });
    return changed ? toks.join(' ') : null;
  }

  function scoreCourse(c, toks) {
    var s = 0;
    for (var i = 0; i < toks.length; i++) { var t = toks[i]; if (c.ft.indexOf(t) >= 0) s += 10; else if (c.f.indexOf(t) >= 0) s += 3; else return 0; }
    return s;
  }
  function scoreSec(x, toks) {
    var s = 0;
    for (var i = 0; i < toks.length; i++) {
      var t = toks[i], n = x.f ? x.f.split(t).length - 1 : 0, inT = x.ft.indexOf(t) >= 0;
      if (!n && !inT) return 0;
      s += Math.min(n, 8) + (inT ? 6 : 0);
    }
    return s;
  }
  function wordStart(f, t) { var i = f.indexOf(t); while (i >= 0) { if (i === 0 || !/[a-z0-9]/.test(f.charAt(i - 1))) return true; i = f.indexOf(t, i + 1); } return false; }
  function scoreGl(e, qf, toks) {
    if (e.fa.indexOf(qf) >= 0) return 100;
    if (e.f.indexOf(qf) >= 0 && wordStart(e.f, qf)) return 60;
    return toks.every(function (t) { return wordStart(e.f, t); }) ? 20 : 0;
  }
  function snippet(x, toks) {
    var f = x.f, p = -1, i;
    for (i = 0; i < toks.length; i++) { var k = f.indexOf(toks[i]); if (k >= 0 && (p < 0 || k < p)) p = k; }
    if (p < 0) return esc(x.x.slice(0, 160)) + (x.x.length > 160 ? '…' : '');
    var a = Math.max(0, p - 50), b = Math.min(x.x.length, p + 110);
    var win = x.x.slice(a, b), fw = f.slice(a, b), marks = [];
    toks.forEach(function (t) { var k = fw.indexOf(t); while (k >= 0) { marks.push([k, k + t.length]); k = fw.indexOf(t, k + t.length); } });
    marks.sort(function (m, n) { return m[0] - n[0]; });
    var out = '', pos = 0;
    marks.forEach(function (m) { if (m[0] < pos) return; out += esc(win.slice(pos, m[0])) + '<mark>' + esc(win.slice(m[0], m[1])) + '</mark>'; pos = m[1]; });
    out += esc(win.slice(pos));
    return (a ? '…' : '') + out + (b < x.x.length ? '…' : '');
  }
  function search(qf) {
    var vs = variants(qf), cs = [], ss = [], gs = [];
    core.courses.forEach(function (c) {
      if (gfilter !== 'all' && c.g !== gfilter) return;
      var best = 0; vs.forEach(function (v) { var s = scoreCourse(c, tokensOf(v)); if (s > best) best = s; });
      if (best) cs.push({ c: c, s: best });
    });
    core.sections.forEach(function (x) {
      if (gfilter !== 'all' && x.g !== gfilter) return;
      var best = 0, bt = null;
      vs.forEach(function (v) { var t = tokensOf(v), s = scoreSec(x, t); if (s > best) { best = s; bt = t; } });
      if (best) ss.push({ x: x, s: best, t: bt });
    });
    core.gl.forEach(function (e) { var best = 0; vs.forEach(function (v) { var s = scoreGl(e, v, tokensOf(v)); if (s > best) best = s; }); if (best) gs.push({ e: e, s: best }); });
    cs.sort(function (a, b) { return b.s - a.s; }); ss.sort(function (a, b) { return b.s - a.s; }); gs.sort(function (a, b) { return b.s - a.s; });
    var ts = [];
    core.cats.forEach(function (t) {
      if (gfilter !== 'all' && t.g !== gfilter) return;
      var best = 0; vs.forEach(function (v) { var tk = tokensOf(v); if (tk.every(function (x) { return wordStart(t.f, x); })) best = 1; });
      if (best) ts.push(t);
    });
    return { cs: cs, ss: ss, gs: gs, ts: ts };
  }
  function renderGl(gs) {
    return '<h3>Glossaire</h3><ul>' + gs.slice(0, 3).map(function (r) {
      return '<li><a href="glossaire.html#g-' + r.e.id + '"><b>' + esc(r.e.a) + ' <small>' + esc(r.e.l) + '</small></b><span>' + esc(r.e.d) + '</span></a></li>';
    }).join('') + '</ul>';
  }
  function render() {
    if (!core) return;
    var raw = q.value.trim(), qf = fold(raw), html = '';
    if (!qf) {
      var gl = core.groups.map(function (g) {
        return '<li><a class="g-' + g.id + '" href="' + g.href + '"><b><i></i>' + esc(g.name) + '</b><span>' + g.n + ' cours</span></a></li>';
      }).join('');
      res.innerHTML = '<h3>Domaines</h3><ul>' + gl + '</ul><h3>Idées de recherche</h3><ul>' +
        ['LPP', 'IUD', 'matériovigilance', 'classe III', 'stérilisation', 'PMCF'].map(function (w) { return '<li><a href="#" data-q="' + w + '"><b>' + w + '</b></a></li>'; }).join('') + '</ul>';
      return;
    }
    wantedGroups().forEach(ensureText);
    var r = search(qf), note = '';
    if (!r.cs.length && !r.ss.length && !r.gs.length && !r.ts.length) {
      var fixed = correct(qf);
      if (fixed) { r = search(fixed); qf = fixed; if (r.cs.length || r.ss.length || r.gs.length) note = '<p class="note">Résultats pour « <b>' + esc(fixed) + '</b> » (orthographe corrigée).</p>'; }
    }
    var toks = tokensOf(qf);
    if (pending) note += '<p class="note">Chargement du texte intégral… les résultats se complètent.</p>';
    html = note;
    if (r.gs.length && r.gs[0].s >= 60) html += renderGl(r.gs);
    if (r.ts.length) {
      html += '<h3>Catégories</h3><ul>' + r.ts.slice(0, 4).map(function (t) {
        return '<li><a class="g-' + t.g + '" href="' + t.href + '"><b><i></i>' + esc(t.name) + ' <small>' + (t.n ? t.n + ' cours' : 'à venir') + '</small></b><span>' + esc(t.gn) + ' · ' + esc(t.sub) + '</span></a></li>';
      }).join('') + '</ul>';
    }
    if (r.cs.length) {
      html += '<h3>Cours</h3><ul>' + r.cs.slice(0, 6).map(function (x) {
        return '<li><a class="g-' + x.c.g + '" href="' + x.c.p + '.html"><b><i></i>' + esc(x.c.t) + '</b><span>' + esc(x.c.gn) + ' · ' + esc(x.c.s) + '</span></a></li>';
      }).join('') + '</ul>';
    }
    if (r.gs.length && r.gs[0].s < 60) html += renderGl(r.gs);
    if (r.ss.length) {
      html += '<h3>Passages (' + r.ss.length + ')</h3><ul>' + r.ss.slice(0, 10).map(function (x) {
        return '<li><a class="g-' + x.x.g + '" href="' + x.x.p + '.html#' + x.x.id + '"><b><i></i>' + esc(x.x.c.s) + ' › ' + esc(x.x.t) + '</b><span>' + (x.x.x ? snippet(x.x, x.t) : '') + '</span></a></li>';
      }).join('') + '</ul>';
    }
    if (!r.cs.length && !r.ss.length && !r.gs.length && !r.ts.length) {
      if (!pending) html += '<p class="empty">Aucun résultat pour « ' + esc(raw) + ' »' + (gfilter !== 'all' ? ' dans ce domaine. Essaie « Tout »' : '') + '.</p>';
    }
    res.innerHTML = html;
    var first = $('a', res); if (first) first.classList.add('act');
  }
  on(q, 'input', function () { loadCore(render); });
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

  // ---- fraîcheur : âge de la dernière mise à jour, calculé à la date du jour -----------------
  var STALE = 183, OLD = 365, DAY = 86400000;
  function ageDays(iso) { var p = iso.split('-'); return Math.floor((Date.now() - new Date(+p[0], +p[1] - 1, +p[2]).getTime()) / DAY); }
  function ageText(d) {
    if (d < 0) return '';
    if (d < 14) return d < 2 ? 'aujourd’hui' : 'il y a ' + d + ' jours';
    if (d < 60) return 'il y a ' + Math.round(d / 7) + ' semaines';
    if (d < 700) return 'il y a ' + Math.round(d / 30.4) + ' mois';
    return 'il y a ' + (Math.round(d / 36.5) / 10).toString().replace('.', ',') + ' ans';
  }
  $$('time[data-fresh]').forEach(function (t) {
    var iso = t.getAttribute('datetime'); if (!iso) return;
    var d = ageDays(iso), long = t.getAttribute('data-fresh') === 'long', stale = d > STALE;
    var extra = (long && ageText(d) ? ' <span class="ago">· ' + ageText(d) + '</span>' : '') +
      (stale ? ' <span class="badge-stale' + (d > OLD ? ' old' : '') + '">À revérifier</span>' : '');
    if (extra) t.insertAdjacentHTML('afterend', extra);
    var box = $('#fresh');
    if (long && stale && box) {
      box.hidden = false;
      box.innerHTML = '<b>Ce cours date de ' + (d > OLD ? 'plus d’un an' : 'plus de six mois') + '.</b> Dernière mise à jour : ' + esc(t.textContent) +
        '. Les textes réglementaires, les gammes et les remboursements évoluent : vérifier la source avant de s’y fier.';
    }
  });
  var fd = $('#fresh-data'), stale = $('#stale');
  if (fd && stale) {
    var rows = JSON.parse(fd.textContent).filter(function (r) { return ageDays(r[2]) > STALE; }).sort(function (a, b) { return a[2] < b[2] ? -1 : 1; });
    if (rows.length) {
      stale.hidden = false;
      $('#stale-list').innerHTML = rows.map(function (r) {
        return '<li><a class="card g-' + r[4] + '" href="' + r[0] + '.html"><span class="no">' + esc(r[5]) + '</span><b>' + esc(r[1]) + '</b><span class="meta-line"><span class="when">Mis à jour le ' + esc(r[3]) +
          ' <span class="badge-stale' + (ageDays(r[2]) > OLD ? ' old' : '') + '">' + ageText(ageDays(r[2])) + '</span></span></span></a></li>';
      }).join('');
    }
  }

  // ---- infobulles du glossaire (définitions chargées à la première interaction) -----------------
  var tipEl = null, tipFor = null, tipTimer = null, glState = 0;
  function withGlossary(cb) {
    if (window.__GL) return cb();
    if (glState === 1) return;
    glState = 1;
    loadScript('assets/glossaire.js', function () { glState = 2; cb(); }, function () { glState = 0; });
  }
  function hideTip() { clearTimeout(tipTimer); if (tipEl) tipEl.hidden = true; tipFor = null; }
  function showTip(el) {
    withGlossary(function () {
      var e = window.__GL[el.getAttribute('data-g')]; if (!e) return;
      if (!tipEl) {
        tipEl = doc.createElement('div'); tipEl.className = 'gltip'; tipEl.setAttribute('role', 'tooltip'); tipEl.id = 'gltip';
        on(tipEl, 'mouseenter', function () { clearTimeout(tipTimer); });
        on(tipEl, 'mouseleave', hideTip);
        doc.body.appendChild(tipEl);
      }
      tipFor = el;
      tipEl.innerHTML = '<b>' + esc(e[0]) + '</b><i>' + esc(e[1]) + '</i><p>' + esc(e[2]) + '</p><a href="glossaire.html#g-' + el.getAttribute('data-g') + '">Voir dans le glossaire →</a>';
      tipEl.hidden = false;
      el.setAttribute('aria-describedby', 'gltip');
      var r = el.getBoundingClientRect(), w = tipEl.offsetWidth, h = tipEl.offsetHeight, vw = doc.documentElement.clientWidth;
      var left = Math.max(8, Math.min(vw - w - 8, r.left + r.width / 2 - w / 2));
      var top = r.bottom + 8; if (top + h > window.innerHeight - 8 && r.top - h - 8 > 8) top = r.top - h - 8;
      tipEl.style.left = (left + window.pageXOffset) + 'px'; tipEl.style.top = (top + window.pageYOffset) + 'px';
    });
  }
  on(doc, 'mouseover', function (e) { var a = e.target.closest && e.target.closest('abbr.gl'); if (a) { clearTimeout(tipTimer); if (tipFor !== a) showTip(a); } });
  on(doc, 'mouseout', function (e) { var a = e.target.closest && e.target.closest('abbr.gl'); if (a) { clearTimeout(tipTimer); tipTimer = setTimeout(hideTip, 250); } });
  on(doc, 'focusin', function (e) { var a = e.target.closest && e.target.closest('abbr.gl'); if (a) showTip(a); });
  on(doc, 'focusout', function (e) { if (e.target.closest && e.target.closest('abbr.gl')) tipTimer = setTimeout(hideTip, 150); });
  on(doc, 'click', function (e) { var a = e.target.closest && e.target.closest('abbr.gl'); if (a) { if (tipFor === a && tipEl && !tipEl.hidden && e.detail === 0) hideTip(); else showTip(a); } else if (!e.target.closest('.gltip')) hideTip(); });
  on(doc, 'keydown', function (e) { if (e.key === 'Escape') hideTip(); });

  // ---- glossaire : filtre par texte ------------------------------------------------------------------
  var glq = $('#glq');
  if (glq) {
    var items = $$('.gl-item');
    items.forEach(function (it) { it.setAttribute('data-f', fold(it.textContent)); });
    var catChip = function () { var c = $('.chips[data-filter=".gl-item"] .chip[aria-pressed="true"]'); return c ? c.getAttribute('data-g') : 'all'; };
    var apply = function () {
      var qf = fold(glq.value.trim()), cat = catChip(), n = 0;
      items.forEach(function (it) {
        var ok = (cat === 'all' || it.getAttribute('data-group') === cat) && (!qf || tokensOf(qf).every(function (t) { return it.getAttribute('data-f').indexOf(t) >= 0; }));
        it.hidden = !ok; if (ok) n++;
      });
      $('#gl-empty').hidden = n > 0;
    };
    on(glq, 'input', apply);
    $$('.chips[data-filter=".gl-item"] .chip').forEach(function (c) { on(c, 'click', function () { setTimeout(apply, 0); }); });
    if (location.hash.indexOf('#g-') === 0) { var t = doc.getElementById(decodeURIComponent(location.hash.slice(1))); if (t) { t.classList.add('hit'); } }
  }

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

  // ---- bouton « Copier la trame » --------------------------------------------------------
  $$('[data-copy]').forEach(function (b) {
    on(b, 'click', function () {
      var src = doc.getElementById(b.getAttribute('data-copy')), lab = $('span', b), old = 'Copier la trame';
      function done(ok) {
        lab.textContent = ok ? 'Trame copiée, colle-la dans Word' : 'Texte affiché en bas : copie-le à la main';
        setTimeout(function () { lab.textContent = old; }, 4000);
      }
      function manual() { src.hidden = false; src.select(); var ok = false; try { ok = doc.execCommand('copy'); } catch (e) {} if (ok) src.hidden = true; done(ok); }
      if (navigator.clipboard && window.isSecureContext) navigator.clipboard.writeText(src.value).then(function () { done(true); }, manual); else manual();
    });
  });
})();
