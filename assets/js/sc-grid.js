/* Dark SoundCloud track grid.
   A hidden SoundCloud widget loads the profile; we read its tracks and
   draw our own cards. Clicking a card plays that track through the widget. */
(function () {
  var root = document.querySelector('[data-sc-grid]');
  if (!root) return;
  var profile = root.getAttribute('data-sc-grid');
  var grid = root.querySelector('.sc-grid');
  var statusEl = root.querySelector('.sc-status');
  var widget, sounds = [], current = -1, playing = false, cards = [], lastPlay = 0;

  function fmt(ms) {
    var s = Math.round(ms / 1000), m = Math.floor(s / 60);
    return m + ':' + String(s % 60).padStart(2, '0');
  }
  function splitTitle(t) {
    t = (t || '').replace(/^\s*bharath\s+krishna\s*[-–:|]\s*/i, '');
    var m = t.split(/\s+[-–:|]\s+/);
    return { main: m[0], sub: m.slice(1).join(' · ') };
  }
  function art(s) {
    var u = s.artwork_url || (s.user && s.user.avatar_url) || '';
    return u.replace('-large.', '-t500x500.');
  }
  function fail() {
    root.classList.add('sc--failed');
    statusEl.innerHTML = 'The player couldn’t load here. <a href="' + profile + '" rel="noopener">Listen on SoundCloud →</a>';
  }

  function render() {
    grid.innerHTML = '';
    cards = sounds.map(function (s, i) {
      var t = splitTitle(s.title);
      var el = document.createElement('article');
      el.className = 'sc-card';
      el.innerHTML =
        '<button class="sc-card__art" type="button" aria-label="Play ' + t.main.replace(/"/g, '&quot;') + '">' +
          '<img src="' + art(s) + '" alt="" loading="lazy">' +
          '<span class="sc-card__btn" aria-hidden="true"></span>' +
        '</button>' +
        '<div class="sc-card__body">' +
          '<h3 class="sc-card__title"></h3>' +
          (t.sub ? '<p class="sc-card__sub"></p>' : '') +
          '<div class="sc-card__bar" role="slider" aria-label="Seek" tabindex="0"><span></span></div>' +
          '<p class="sc-card__time"><span class="sc-card__pos">0:00</span><span>' + fmt(s.duration || 0) + '</span></p>' +
        '</div>';
      el.querySelector('.sc-card__title').textContent = t.main;
      if (t.sub) el.querySelector('.sc-card__sub').textContent = t.sub;
      el.querySelector('.sc-card__art').addEventListener('click', function () { toggle(i); });
      el.querySelector('.sc-card__bar').addEventListener('click', function (e) {
        if (i !== current) return toggle(i);
        var r = this.getBoundingClientRect();
        widget.seekTo(Math.max(0, Math.min(1, (e.clientX - r.left) / r.width)) * s.duration);
      });
      grid.appendChild(el);
      return el;
    });
    statusEl.textContent = '';
  }

  function paint() {
    cards.forEach(function (c, i) {
      c.classList.toggle('is-current', i === current);
      c.classList.toggle('is-playing', i === current && playing);
    });
  }

  function toggle(i) {
    if (i === current) { playing ? widget.pause() : widget.play(); return; }
    var prev = cards[current];
    if (prev) { prev.querySelector('.sc-card__bar span').style.width = '0'; prev.querySelector('.sc-card__pos').textContent = '0:00'; }
    current = i; playing = false; paint();
    cards[i].classList.add('is-loading');
    widget.skip(i);
    widget.play();
    // Some phones block audio started this way; fall back to SoundCloud's own player for this track.
    var t0 = Date.now();
    setTimeout(function () {
      cards[i].classList.remove('is-loading');
      if (lastPlay < t0 && current === i && !playing) inlinePlayer(i);
    }, 4000);
  }

  function inlinePlayer(i) {
    var s = sounds[i], c = cards[i];
    if (!s.permalink_url || c.querySelector('iframe')) return;
    var box = c.querySelector('.sc-card__art');
    box.outerHTML = '<div class="sc-card__art sc-card__art--embed"><iframe allow="autoplay" title="SoundCloud player" src="https://w.soundcloud.com/player/?url=' +
      encodeURIComponent(s.permalink_url) + '&color=%237d1d1d&visual=true&auto_play=true&show_comments=false&show_user=false&hide_related=true&show_teaser=false"></iframe></div>';
  }

  function loadSounds(tries) {
    widget.getSounds(function (list) {
      list = (list || []).filter(Boolean);
      var incomplete = list.some(function (s) { return !s.title; });
      if ((incomplete || !list.length) && tries > 0) return setTimeout(function () { loadSounds(tries - 1); }, 700);
      sounds = list.filter(function (s) { return s.title; });
      if (!sounds.length) return fail();
      render();
    });
  }

  function start() {
    var iframe = document.createElement('iframe');
    iframe.className = 'sc-hidden';
    iframe.allow = 'autoplay';
    iframe.title = 'SoundCloud engine';
    iframe.setAttribute('aria-hidden', 'true');
    iframe.tabIndex = -1;
    iframe.src = 'https://w.soundcloud.com/player/?url=' + encodeURIComponent(profile) + '&auto_play=false&visual=false&show_comments=false&hide_related=true';
    root.appendChild(iframe);
    widget = SC.Widget(iframe);
    var ready = false;
    widget.bind(SC.Widget.Events.READY, function () { ready = true; loadSounds(8); });
    widget.bind(SC.Widget.Events.PLAY, function () {
      lastPlay = Date.now();
      if (cards[current]) cards[current].classList.remove('is-loading');
      widget.getCurrentSoundIndex(function (idx) { if (typeof idx === 'number') current = idx; playing = true; paint(); });
    });
    widget.bind(SC.Widget.Events.PAUSE, function () { playing = false; paint(); });
    widget.bind(SC.Widget.Events.FINISH, function () { playing = false; paint(); });
    widget.bind(SC.Widget.Events.PLAY_PROGRESS, function (e) {
      var c = cards[current]; if (!c) return;
      c.querySelector('.sc-card__bar span').style.width = (e.relativePosition * 100) + '%';
      c.querySelector('.sc-card__pos').textContent = fmt(e.currentPosition);
    });
    setTimeout(function () { if (!sounds.length) fail(); }, 12000);
  }

  // Load SoundCloud's widget API only when the section is near the screen.
  function boot() {
    if (window.SC && SC.Widget) return start();
    var s = document.createElement('script');
    s.src = 'https://w.soundcloud.com/player/api.js';
    s.onload = start; s.onerror = fail;
    document.head.appendChild(s);
  }
  if ('IntersectionObserver' in window) {
    var io = new IntersectionObserver(function (es) { if (es[0].isIntersecting) { io.disconnect(); boot(); } }, { rootMargin: '600px' });
    io.observe(root);
  } else boot();
})();
