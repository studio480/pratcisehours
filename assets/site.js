/* PRACTISE HOURS — site behaviour */
(() => {
  const $ = (s, r = document) => r.querySelector(s);
  const $$ = (s, r = document) => [...r.querySelectorAll(s)];
  const reduce = matchMedia('(prefers-reduced-motion: reduce)').matches;
  const SB = { url: 'https://qpvyrqxnpzvcpbjuwqun.supabase.co', key: 'sb_publishable_50jJKvjuFm9IiWXZFV6RLA_KxGxGkoK' };

  /* ── smooth scroll ─────────────────────────────────────────── */
  let lenis = null;
  if (window.Lenis && !reduce) {
    lenis = new Lenis({ lerp: 0.09, smoothWheel: true });
    if (window.gsap && window.ScrollTrigger) {
      gsap.registerPlugin(ScrollTrigger);
      lenis.on('scroll', ScrollTrigger.update);
      gsap.ticker.add(t => lenis.raf(t * 1000));
      gsap.ticker.lagSmoothing(0);
    } else {
      const raf = t => { lenis.raf(t); requestAnimationFrame(raf); };
      requestAnimationFrame(raf);
    }
  } else if (window.gsap && window.ScrollTrigger) gsap.registerPlugin(ScrollTrigger);

  const scrollTo = (target, pos) => {
    const el = typeof target === 'string' ? $(target) : target;
    if (!el) return;
    // 'center' puts the target ~40% down the screen so what's above it (e.g. the 1.9 title) stays in view
    const headH = ($('.site-head')?.offsetHeight || 70) + (innerWidth < 700 ? 56 : 24);
    const off = pos === 'center' ? -(innerHeight * 0.42) : -headH;
    if (lenis) { lenis.start(); lenis.scrollTo(el, { offset: off, duration: 1.4, force: true }); }
    else { const y = el.getBoundingClientRect().top + scrollY + off; scrollTo0({ top: y, behavior: reduce ? 'auto' : 'smooth' }); }
  };
  const scrollTo0 = (o) => window.scrollTo(o);
  const closeMenu = () => {
    if (!document.body.classList.contains('menu-open')) return;
    document.body.classList.remove('menu-open');
    $('.menu-btn')?.setAttribute('aria-expanded', 'false');
    if (lenis) lenis.start();
  };
  $$('a[href^="#"]').forEach(a => a.addEventListener('click', e => {
    const id = a.getAttribute('href');
    if (id.length < 2 || !$(id)) return;
    e.preventDefault();
    closeMenu();
    const s = $(id);
    if (s.classList.contains('session') && !s.classList.contains('open')) toggleSession(s, true);
    const tgt = (a.dataset.to && $(a.dataset.to)) || s;
    // wait a frame so the menu overlay has closed before measuring
    requestAnimationFrame(() => scrollTo(tgt, a.dataset.pos));
    if (history.replaceState) history.replaceState(null, '', id);
  }));
  // arriving with a hash (e.g. from the QR code to /#next)
  addEventListener('load', () => {
    const h = location.hash; if (!h || h.length < 2) return;
    const link = $(`.nav a[href="${h}"]`);
    const tgt = (link && link.dataset.to && $(link.dataset.to)) || $(h);
    if (tgt) setTimeout(() => scrollTo(tgt, link && link.dataset.pos), 300);
  });

  /* ── header: hide on scroll down, menu ─────────────────────── */
  const head = $('.site-head');
  let lastY = 0;
  const onScroll = (y) => {
    if (document.body.classList.contains('menu-open')) return;
    head.classList.toggle('hide', y > 300 && y > lastY + 4);
    if (y < lastY - 4 || y < 300) head.classList.remove('hide');
    lastY = y;
  };
  if (lenis) lenis.on('scroll', e => onScroll(e.scroll)); else addEventListener('scroll', () => onScroll(scrollY), { passive: true });
  $('.menu-btn')?.addEventListener('click', () => {
    const open = document.body.classList.toggle('menu-open');
    $('.menu-btn').setAttribute('aria-expanded', open);
    if (lenis) open ? lenis.stop() : lenis.start();
  });
  // active nav item
  const navLinks = $$('.nav a[href^="#"]');
  const io = new IntersectionObserver(es => es.forEach(e => {
    if (!e.isIntersecting) return;
    navLinks.forEach(a => a.classList.toggle('on', a.getAttribute('href') === '#' + e.target.dataset.nav));
  }), { rootMargin: '-45% 0px -50% 0px' });
  $$('[data-nav]').forEach(s => io.observe(s));

  /* ── reveals ───────────────────────────────────────────────── */
  const rio = new IntersectionObserver(es => es.forEach(e => {
    if (e.isIntersecting) { e.target.classList.add('in'); rio.unobserve(e.target); }
  }), { rootMargin: '0px 0px -10% 0px' });
  $$('.rv').forEach((el, i) => { el.style.transitionDelay = (el.dataset.d || 0) + 'ms'; rio.observe(el); });

  /* ── hero intro + parallax ─────────────────────────────────── */
  if (window.gsap && !reduce) {
    gsap.from('.hero-title .ln>span', { yPercent: 110, duration: 1.4, ease: 'expo.out', stagger: .12, delay: .15 });
    gsap.from('.hero-float', { y: 120, opacity: 0, duration: 1.6, ease: 'expo.out', stagger: .12, delay: .45 });
    if (window.ScrollTrigger) {
      $$('.hero-float').forEach((el, i) => gsap.to(el, { y: -160 - i * 70, ease: 'none', scrollTrigger: { trigger: '.hero', start: 'top top', end: 'bottom top', scrub: true } }));
      gsap.to('.hero-title', { yPercent: -12, ease: 'none', scrollTrigger: { trigger: '.hero', start: 'top top', end: 'bottom top', scrub: true } });
      // gentle drift on session photos
      $$('[data-drift]').forEach(el => gsap.fromTo(el, { y: 40 }, { y: -40, ease: 'none', scrollTrigger: { trigger: el, start: 'top bottom', end: 'bottom top', scrub: true } }));
      // horizontal film strips move with scroll
      $$('.strip').forEach(st => {
        const tr = $('.strip-track', st);
        gsap.fromTo(tr, { x: 0 }, { x: () => -(tr.scrollWidth - st.clientWidth), ease: 'none', scrollTrigger: { trigger: st, start: 'top 85%', end: 'bottom 5%', scrub: .6, invalidateOnRefresh: true } });
      });
    }
  }

  /* ── sessions slide open ───────────────────────────────────── */
  function toggleSession(s, force) {
    const open = force ?? !s.classList.contains('open');
    s.classList.toggle('open', open);
    $('.s-bar', s).setAttribute('aria-expanded', open);
    $$('video[data-auto]', s).forEach(v => open ? setTimeout(() => v.play().catch(() => {}), 500) : v.pause());
    setTimeout(() => { window.ScrollTrigger && ScrollTrigger.refresh(); lenis && lenis.resize(); }, 950);
  }
  $$('.session .s-bar').forEach(b => b.addEventListener('click', () => toggleSession(b.closest('.session'))));
  window.__toggleSession = toggleSession;

  /* ── lightbox ──────────────────────────────────────────────── */
  const G = window.GALLERIES || {};
  const lb = $('#lightbox'), lbImg = $('.lb-img', lb), lbCount = $('.lb-count', lb), lbCap = $('.lb-cap', lb);
  let cur = { set: [], i: 0, cap: '', by: null };
  const show = () => {
    lbImg.style.opacity = 0;
    const src = cur.set[cur.i];
    const im = new Image(); im.onload = () => { lbImg.src = src; lbImg.style.opacity = 1; }; im.src = src;
    lbCount.textContent = `${cur.i + 1} / ${cur.set.length}`;
    const who = cur.by && cur.by[cur.i];
    lbCap.textContent = cur.cap;
    if (who) { const a = document.createElement('a'); a.href = `https://instagram.com/${who}`; a.target = '_blank'; a.rel = 'noopener'; a.textContent = `@${who}`; lbCap.append(' · Photo by ', a); }
  };
  const openLB = (key, i = 0) => {
    const g = G[key]; if (!g) return;
    cur = { set: g.photos, i, cap: g.title, by: g.by };
    lb.classList.add('open'); lb.setAttribute('aria-hidden', 'false'); lenis && lenis.stop(); show();
  };
  const closeLB = () => { lb.classList.remove('open'); lb.setAttribute('aria-hidden', 'true'); lenis && lenis.start(); };
  const step = d => { cur.i = (cur.i + d + cur.set.length) % cur.set.length; show(); };
  $$('[data-gallery]').forEach(el => el.addEventListener('click', e => { e.preventDefault(); openLB(el.dataset.gallery, +(el.dataset.i || 0)); }));
  $('.lb-prev', lb).onclick = () => step(-1); $('.lb-next', lb).onclick = () => step(1); $('.lb-close', lb).onclick = closeLB;
  lb.addEventListener('click', e => { if (e.target === lb) closeLB(); });
  let tx = 0; lb.addEventListener('touchstart', e => tx = e.touches[0].clientX, { passive: true });
  lb.addEventListener('touchend', e => { const dx = e.changedTouches[0].clientX - tx; if (Math.abs(dx) > 40) step(dx < 0 ? 1 : -1); });
  addEventListener('keydown', e => {
    if (lb.classList.contains('open')) { if (e.key === 'Escape') closeLB(); if (e.key === 'ArrowRight') step(1); if (e.key === 'ArrowLeft') step(-1); }
    if (e.key === 'Escape' && $('#credits-modal').classList.contains('open')) closeModal();
  });

  /* ── videos: autoplay muted in view, tap for sound / load iframe ── */
  const vio = new IntersectionObserver(es => es.forEach(e => {
    const v = e.target;
    if (e.isIntersecting && v.closest('.session')?.classList.contains('open') !== false) v.play().catch(() => {});
    else v.pause();
  }), { threshold: .35 });
  $$('video[data-auto]').forEach(v => vio.observe(v));
  $$('.vid .sound').forEach(b => b.addEventListener('click', e => {
    e.stopPropagation(); const v = $('video', b.closest('.vid')); v.muted = !v.muted; b.textContent = v.muted ? 'Sound on' : 'Sound off';
    if (!v.muted) { v.currentTime = 0; v.play(); }
  }));
  $$('.vid[data-iframe]').forEach(box => {
    const load = () => {
      if (box.dataset.loaded) return; box.dataset.loaded = 1;
      box.innerHTML = `<iframe src="${box.dataset.iframe}" allow="autoplay; fullscreen; encrypted-media" allowfullscreen scrolling="no" title="${box.dataset.title || 'Video'}"></iframe>`;
    };
    box.addEventListener('click', load);
    box.addEventListener('keydown', e => { if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); load(); } });
  });

  /* ── countdown to next session ─────────────────────────────── */
  const cd = $('[data-countdown]');
  if (cd) {
    const t = new Date(cd.dataset.countdown).getTime();
    const tick = () => {
      let d = Math.max(0, t - Date.now());
      const parts = [86400000, 3600000, 60000].map(u => { const n = Math.floor(d / u); d -= n * u; return n; });
      $$('b', cd).forEach((b, i) => b.textContent = String(parts[i]).padStart(2, '0'));
      if (t - Date.now() <= 0) { cd.innerHTML = '<div><b>Live</b><span>Happening now / just happened</span></div>'; return; }
      setTimeout(tick, 15000);
    };
    tick();
  }

  /* ── live credits (approved contributions) ─────────────────── */
  const esc = s => String(s ?? '').replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
  $$('[data-live-credits]').forEach(async box => {
    try {
      const r = await fetch(`${SB.url}/rest/v1/contributions?select=handle,role&session=eq.${encodeURIComponent(box.dataset.liveCredits)}&order=created_at.asc`, { headers: { apikey: SB.key } });
      if (!r.ok) return;
      const rows = await r.json(); if (!rows.length) return;
      const by = {}; rows.forEach(x => (by[x.role] ||= new Set()).add(x.handle));
      $('.lc-roles', box).innerHTML = Object.entries(by).map(([role, hs]) => `<div><h4>${esc(role)}</h4>${[...hs].map(h => `<a href="https://instagram.com/${esc(h)}" target="_blank" rel="noopener">@${esc(h)}</a>`).join('')}</div>`).join('');
      box.hidden = false;
    } catch (e) {}
  });

  /* ── credits modal (uses the existing `contribute` function) ── */
  const md = $('#credits-modal');
  const ROLES = ['Model', 'Photographer', 'Videographer', 'Stylist', 'Hair & MUA', 'Director', 'Creative', 'Assistant', 'Other'];
  let code = '', myRole = '';
  const stepTo = n => $$('.md-step', md).forEach(s => s.hidden = s.dataset.step != n);
  const openModal = () => { md.classList.add('open'); md.setAttribute('aria-hidden', 'false'); lenis && lenis.stop(); stepTo(1); setTimeout(() => $('#cr-code').focus(), 300); };
  const closeModal = () => { md.classList.remove('open'); md.setAttribute('aria-hidden', 'true'); lenis && lenis.start(); };
  $$('[data-open-credits]').forEach(b => b.addEventListener('click', e => { e.preventDefault(); openModal(); }));
  // QR / poster links: /?code=XXXX-XXXX#credit opens the form with the session code filled in and checked
  { const qp = new URLSearchParams(location.search);
    if (qp.has('code') || location.hash === '#credit') addEventListener('load', () => setTimeout(() => {
      openModal();
      const c = (qp.get('code') || '').trim().toUpperCase();
      if (c) { $('#cr-code').value = c; $('#cr-check').click(); }
    }, 600)); }
  $('.md-close', md).onclick = closeModal; md.addEventListener('click', e => { if (e.target === md) closeModal(); });
  const call = async body => {
    const r = await fetch(`${SB.url}/functions/v1/contribute`, { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(body) });
    return r.json().catch(() => ({ ok: false, error: 'Something went wrong. Try again.' }));
  };
  const roleChips = $('#cr-roles');
  roleChips.innerHTML = ROLES.map(r => `<label><input type="radio" name="cr-role" value="${r}"><span>${r}</span></label>`).join('');
  roleChips.addEventListener('change', e => myRole = e.target.value);
  const addRow = () => {
    if ($$('.crew-row', md).length >= 10) return;
    const row = document.createElement('div'); row.className = 'crew-row';
    row.innerHTML = `<div class="field" style="margin:0"><input placeholder="@handle" aria-label="Their Instagram handle"></div><select aria-label="Their role"><option value="">Role</option>${ROLES.map(r => `<option>${r}</option>`).join('')}</select><button type="button" aria-label="Remove">×</button>`;
    $('button', row).onclick = () => row.remove();
    $('#cr-crew').appendChild(row);
  };
  $('#cr-add').onclick = addRow;
  $('#cr-check').onclick = async () => {
    const msg = $('#cr-msg1'); msg.textContent = 'Checking…'; msg.className = 'form-msg';
    const res = await call({ action: 'check', code: $('#cr-code').value });
    if (!res.ok) { msg.textContent = res.error || "That code isn't valid."; msg.className = 'form-msg err'; return; }
    code = $('#cr-code').value; $('#cr-label').textContent = res.label || `Session ${res.session}`; msg.textContent = '';
    if (!$$('.crew-row', md).length) addRow();
    stepTo(2);
  };
  $('#cr-send').onclick = async () => {
    const msg = $('#cr-msg2'); msg.className = 'form-msg';
    const me = $('#cr-me').value.trim();
    if (!me || !myRole) { msg.textContent = 'Add your handle and pick your role.'; msg.className = 'form-msg err'; return; }
    const crew = $$('.crew-row', md).map(r => ({ handle: $('input', r).value.trim(), role: $('select', r).value })).filter(c => c.handle);
    const missing = crew.find(c => !c.role); if (missing) { msg.textContent = `Pick a role for ${missing.handle}.`; msg.className = 'form-msg err'; return; }
    if (!$('#cr-consent').checked) { msg.textContent = 'Please tick the box to confirm everyone is happy to be credited.'; msg.className = 'form-msg err'; return; }
    msg.textContent = 'Sending…';
    const res = await call({ action: 'submit', code, you: { handle: me, role: myRole }, crew, project: $('#cr-project').value.trim(), link: $('#cr-link').value.trim(), website: $('#cr-web').value });
    if (!res.ok) { msg.textContent = res.error || 'Something went wrong.'; msg.className = 'form-msg err'; return; }
    stepTo(3);
  };

  /* ── get involved form (Web3Forms) ─────────────────────────── */
  const gf = $('#gi-form');
  gf?.addEventListener('submit', async e => {
    e.preventDefault();
    const msg = $('.form-msg', gf); msg.className = 'form-msg';
    const f = new FormData(gf);
    if (!f.get('name') || !f.get('email')) { msg.textContent = 'Add your name and email.'; msg.className = 'form-msg err'; return; }
    const payload = {
      access_key: '190ace1c-0ccb-4f75-a0ea-4c67a6e0c865', subject: 'New Practise Hours signup (website)', from_name: 'Practise Hours · Get Involved',
      name: f.get('name'), email: f.get('email'), roles: f.getAll('roles').join(', ') || '—', instagram: f.get('instagram') || '—',
      portfolio: f.get('portfolio') || '—', about: f.get('about') || '—', botcheck: !!f.get('botcheck')
    };
    const btn = $('button[type=submit]', gf); btn.disabled = true; msg.textContent = 'Sending…';
    try {
      const r = await fetch('https://api.web3forms.com/submit', { method: 'POST', headers: { 'Content-Type': 'application/json', Accept: 'application/json' }, body: JSON.stringify(payload) });
      const d = await r.json();
      if (d.success) { gf.reset(); msg.textContent = "Sent. We'll be in touch before the next session."; }
      else throw new Error(d.message);
    } catch (err) { msg.textContent = "Couldn't send right now. DM us on Instagram instead."; msg.className = 'form-msg err'; }
    btn.disabled = false;
  });

  const ef = $('#enq-form');
  ef?.addEventListener('submit', async e => {
    e.preventDefault();
    const msg = $('.form-msg', ef); msg.className = 'form-msg';
    const f = new FormData(ef);
    const email = (f.get('email') || '').trim();
    if (!f.get('name') || !f.get('company') || !f.get('message')) { msg.textContent = 'Add your name, business and a few words about it.'; msg.className = 'form-msg err'; return; }
    if (!/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(email)) { msg.textContent = 'Check your email address.'; msg.className = 'form-msg err'; return; }
    const payload = {
      access_key: '190ace1c-0ccb-4f75-a0ea-4c67a6e0c865', subject: `New business enquiry: ${f.get('company')}`, from_name: 'Practise Hours · Work with us',
      replyto: email, name: f.get('name'), business: f.get('company'), email, phone: f.get('phone') || '—',
      services: f.getAll('services').join(', ') || '—', date: f.get('date') || '—', guests: f.get('guests') || '—',
      location: f.get('location') || '—', message: f.get('message'), botcheck: !!f.get('botcheck')
    };
    const btn = $('button[type=submit]', ef); btn.disabled = true; msg.textContent = 'Sending…';
    try {
      const r = await fetch('https://api.web3forms.com/submit', { method: 'POST', headers: { 'Content-Type': 'application/json', Accept: 'application/json' }, body: JSON.stringify(payload) });
      const d = await r.json();
      if (d.success) { ef.reset(); msg.textContent = "Thanks, it's with us. We'll reply by email."; }
      else throw new Error(d.message);
    } catch (err) { msg.textContent = "Couldn't send right now. Email studio@practisehours.com instead."; msg.className = 'form-msg err'; }
    btn.disabled = false;
  });

  // refresh triggers once images settle
  addEventListener('load', () => window.ScrollTrigger && ScrollTrigger.refresh());
})();
