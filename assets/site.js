/* Script du site multi-pages : sommaire actif, ouverture des blocs repliés, recherche plein texte. */
(function () {
  // ---- ancre : ouvrir le bloc replié qui contient la cible (planches), puis y aller
  function openTarget() {
    var h = decodeURIComponent(location.hash.replace(/^#/, ''));
    if (!h) return;
    var t = document.getElementById(h);
    if (!t) return;
    var d = t.closest('details');
    if (d && !d.open) { d.open = true; t.scrollIntoView(); }
  }
  window.addEventListener('hashchange', openTarget);
  openTarget();

  // ---- sommaire d'un cours : section en cours de lecture
  var secs = document.querySelectorAll('.course .sec');
  var tocLinks = document.querySelectorAll('.course .toc a');
  function spy() {
    if (!secs.length) return;
    var on = secs[0];
    for (var i = 0; i < secs.length; i++) { if (secs[i].getBoundingClientRect().top < 180) on = secs[i]; }
    tocLinks.forEach(function (a) {
      var here = a.getAttribute('href') === '#' + on.id;
      a.classList.toggle('on', here);
    });
  }
  if (secs.length) {
    var ticking = false;
    window.addEventListener('scroll', function () {
      if (ticking) return; ticking = true;
      requestAnimationFrame(function () { ticking = false; spy(); });
    }, { passive: true });
    spy();
  }

  // ---- recherche plein texte, sans accents ; l'index n'est chargé qu'à la première utilisation
  var q = document.getElementById('q'), box = document.getElementById('results');
  if (!q || !box) return;
  var index = null, loading = false, waiting = [];
  function fold(s) { return s.normalize('NFD').replace(/[̀-ͯ]/g, '').toLowerCase(); }
  function escapeHtml(s) { return s.replace(/[&<>"]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]; }); }

  // charge l'index une seule fois ; tous les appelants sont rappelés une fois prêt
  function load(cb) {
    if (index) return cb();
    waiting.push(cb);
    if (loading) return;
    loading = true;
    var s = document.createElement('script');
    s.src = 'assets/search-index.js';
    s.onload = function () {
      index = (window.__SEARCH_INDEX__ || []).map(function (it) { it.f = fold(it.x); return it; });
      loading = false;
      var todo = waiting; waiting = [];
      todo.forEach(function (f) { f(); });
    };
    s.onerror = function () { loading = false; waiting = []; box.innerHTML = '<li class="empty">La recherche n’a pas pu être chargée.</li>'; box.hidden = false; };
    document.head.appendChild(s);
  }

  function run() {
    var raw = q.value.trim(), term = fold(raw);
    if (term.length < 2) { box.hidden = true; box.innerHTML = ''; return; }
    if (!index) { load(run); return; }  // run sera rappelée, une fois, quand l'index est prêt
    var hits = [];
    index.forEach(function (it) {
      var p = it.f.indexOf(term);
      if (p < 0) return;
      var n = it.f.split(term).length - 1;
      var a = Math.max(0, p - 45), b = Math.min(it.x.length, p + term.length + 70);
      var snip = (a ? '…' : '') + escapeHtml(it.x.slice(a, p)) + '<mark>' + escapeHtml(it.x.slice(p, p + term.length)) + '</mark>' + escapeHtml(it.x.slice(p + term.length, b)) + '…';
      hits.push({ it: it, n: n, snip: snip });
    });
    hits.sort(function (x, y) { return y.n - x.n; });
    box.innerHTML = hits.length
      ? hits.slice(0, 12).map(function (h) {
          return '<li><a href="' + h.it.p + '.html#' + h.it.id + '"><b>' + escapeHtml(h.it.c) + ' › ' + escapeHtml(h.it.t) + '</b><span>' + h.snip + '</span></a></li>';
        }).join('')
      : '<li class="empty">Aucun passage ne contient « ' + escapeHtml(raw) + ' ». Essaie un mot plus court.</li>';
    box.hidden = false;
  }
  q.addEventListener('input', run);
  q.addEventListener('focus', function () { if (q.value.trim().length >= 2) run(); else load(function () {}); });
  q.addEventListener('keydown', function (e) { if (e.key === 'Escape') { box.hidden = true; q.blur(); } });
  box.addEventListener('click', function (e) { if (e.target.closest('a')) box.hidden = true; });
  document.addEventListener('click', function (e) { if (!e.target.closest('.search')) box.hidden = true; });
})();
