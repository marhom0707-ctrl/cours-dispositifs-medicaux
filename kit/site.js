(function () {
  var COURSES = __COURSE_IDS__;
  var views = {};
  document.querySelectorAll('.view').forEach(function (v) { views[v.id.replace('view-', '')] = v; });
  var navLinks = document.querySelectorAll('[data-nav]');
  var current = null;

  function viewFor(hash) {
    if (!hash || hash === 'accueil') return 'accueil';
    if (hash === 'comparer' || hash === 'planches') return hash;
    for (var i = 0; i < COURSES.length; i++) {
      if (hash === COURSES[i] || hash.indexOf(COURSES[i] + '-') === 0) return COURSES[i];
    }
    return 'accueil';
  }

  function route() {
    var hash = decodeURIComponent(location.hash.replace(/^#/, ''));
    var name = viewFor(hash);
    Object.keys(views).forEach(function (k) { views[k].hidden = k !== name; });
    var inGroup = views[name].getAttribute('data-in');
    var active = inGroup ? 'g-' + inGroup : (name === 'accueil' && /^g-/.test(hash) ? hash : name);
    navLinks.forEach(function (a) {
      if (a.getAttribute('data-nav') === active) a.setAttribute('aria-current', 'page'); else a.removeAttribute('aria-current');
    });
    var target = hash && hash !== name ? document.getElementById(hash) : null;
    if (target) {
      var fold_ = target.closest('details');
      if (fold_) fold_.open = true;
      target.scrollIntoView();
    }
    else if (current !== name || hash === 'accueil') window.scrollTo(0, 0);
    current = name;
    spy();
  }
  window.addEventListener('hashchange', route);

  // sommaire : section en cours
  function spy() {
    var v = views[current];
    if (!v || !v.classList.contains('course')) return;
    var secs = v.querySelectorAll('.sec'), on = secs[0];
    for (var i = 0; i < secs.length; i++) { if (secs[i].getBoundingClientRect().top < 180) on = secs[i]; }
    v.querySelectorAll('.toc a').forEach(function (a) {
      a.classList.toggle('on', !!on && a.getAttribute('href') === '#' + on.id);
    });
  }
  var ticking = false;
  window.addEventListener('scroll', function () {
    if (ticking) return; ticking = true;
    requestAnimationFrame(function () { ticking = false; spy(); });
  }, { passive: true });

  // recherche plein texte, sans accents
  function fold(s) { return s.normalize('NFD').replace(/[̀-ͯ]/g, '').toLowerCase(); }
  var index = [];
  document.querySelectorAll('.course .sec').forEach(function (sec) {
    var text = sec.textContent.replace(/\s+/g, ' ');
    index.push({ id: sec.id, course: sec.closest('.course').getAttribute('data-course'), title: sec.getAttribute('data-title'), text: text, folded: fold(text) });
  });
  var q = document.getElementById('q'), box = document.getElementById('results');
  function escapeHtml(s) { return s.replace(/[&<>"]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]; }); }
  function search() {
    var term = fold(q.value.trim());
    if (term.length < 2) { box.hidden = true; box.innerHTML = ''; return; }
    var hits = [];
    index.forEach(function (it) {
      var p = it.folded.indexOf(term);
      if (p < 0) return;
      var n = it.folded.split(term).length - 1;
      var a = Math.max(0, p - 45), b = Math.min(it.text.length, p + term.length + 70);
      var snip = (a ? '…' : '') + escapeHtml(it.text.slice(a, p)) + '<mark>' + escapeHtml(it.text.slice(p, p + term.length)) + '</mark>' + escapeHtml(it.text.slice(p + term.length, b)) + '…';
      hits.push({ it: it, n: n, snip: snip });
    });
    hits.sort(function (x, y) { return y.n - x.n; });
    box.innerHTML = hits.length
      ? hits.slice(0, 12).map(function (h) {
          return '<li><a href="#' + h.it.id + '"><b>' + escapeHtml(h.it.course) + ' › ' + escapeHtml(h.it.title) + '</b><span>' + h.snip + '</span></a></li>';
        }).join('')
      : '<li class="empty">Aucun passage ne contient « ' + escapeHtml(q.value.trim()) + ' ». Essaie un mot plus court.</li>';
    box.hidden = false;
  }
  q.addEventListener('input', search);
  q.addEventListener('focus', search);
  q.addEventListener('keydown', function (e) { if (e.key === 'Escape') { box.hidden = true; q.blur(); } });
  box.addEventListener('click', function (e) { if (e.target.closest('a')) { box.hidden = true; } });
  document.addEventListener('click', function (e) { if (!e.target.closest('.search')) box.hidden = true; });

  route();
})();
