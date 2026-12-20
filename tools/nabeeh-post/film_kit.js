// Nabeeh film kit (Dec 2026): scenes described as data, drawn for any time t (film.py films window.seek(t)).
// A page sets window.FILM = {dur, dir, pill, scenes: [...], end: t} and loads this file after its markup.
// Scene: {t0, t1, kicker, h, sub?, pill?, vis: {type, ...}} with vis types:
//   ripple   {icon, label?, badge?: {html, cls, at}, tags?: [{html, at}], y}
//   steps    {title?, items: [{icon, html, at}], y, h}
//   net      {nodes: [{icon, html, x, y, at}], y}               hub = Nabeeh mark
//   chain    {nodes: [{icon, html, at}], y, logo?: index}         a packet runs along the chain
//   callcard {a: {icon|logo, html}, b: {icon|logo, html}, dir: 'out'|'in', title, tags: [{html, at, cls}], y}
//   lanes    {rows: [{icon, html, tag, cls, at}], y}
//   photo    {src, h, fx, fy, zx, zy, zoom, boxes: [{b: [x0,y0,x1,y1] fractions of the photo, label, at, lp: 'b'}], items: [{icon, x, y, at}], tags: [{html, at, cls}], y}
(function () {
  const F = window.FILM, $ = s => document.querySelector(s);
  const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
  const eOut = x => 1 - Math.pow(1 - clamp(x), 3);
  const eIO = x => { x = clamp(x); return x < .5 ? 4 * x * x * x : 1 - Math.pow(-2 * x + 2, 3) / 2; };
  const eBack = x => { x = clamp(x); const c1 = 1.70158, c3 = c1 + 1; return 1 + c3 * Math.pow(x - 1, 3) + c1 * Math.pow(x - 1, 2); };
  const ramp = (t, t0, d) => clamp((t - t0) / d);
  const rise = (el, a, dy = 26) => { el.style.opacity = a; el.style.transform = `translateY(${(1 - a) * dy}px)`; };
  const pop = (el, a) => { el.style.opacity = clamp(a * 1.6); el.style.transform = `scale(${0.6 + 0.4 * eBack(a)})`; };
  const LOGO = `<img src="${F.logo || 'assets/logo_mark.png'}" alt="" style="width:58%;height:auto">`;
  const ic = (x, cls = '', st = '') => `<div class="ic ${cls}" style="${st}">${x === 'logo' ? LOGO : x}</div>`;
  const rtl = F.dir === 'rtl';
  const X = x => rtl ? 920 - x : x;            // scene widths are 920; mirror x for Arabic films

  const stage = $('#stage'), host = $('#scenes');
  const built = F.scenes.map((S, si) => {
    const el = document.createElement('section'); el.className = 'scene';
    el.innerHTML = `<div class="kicker">${S.kicker}</div><h1 class="h">${S.h}</h1>` + (S.sub ? `<p class="sub">${S.sub}</p>` : '') + `<div class="vis"></div>`;
    host.appendChild(el);
    const V = S.vis, vis = el.querySelector('.vis'); vis.style.top = (V.y || 380) + 'px';
    const parts = {};
    if (V.type === 'ripple') {
      vis.innerHTML = `<div class="rip-wrap">${[0, 1, 2].map(() => '<i class="rp"></i>').join('')}${ic(V.icon === 'logo' ? 'logo' : V.icon, 'core')}` +
        (V.badge ? `<span class="badge tag ${V.badge.cls || ''}">${V.badge.html}</span>` : '') + `</div>` +
        (V.label ? `<div class="rlabel">${V.label}</div>` : '') + `<div class="rtags">${(V.tags || []).map(g => `<span class="tag ${g.cls || ''}">${g.html}</span>`).join('')}</div>`;
    } else if (V.type === 'steps') {
      vis.innerHTML = `<div class="card stepcard" style="height:${V.h || 470}px">` + (V.title ? `<div class="sthead">${V.title}</div>` : '') +
        `<div class="stlist"><div class="vline"></div>${V.items.map(it => `<div class="st">${ic(it.icon, 'sic')}<div class="stx">${it.html}</div><span class="ok">${F.check}</span></div>`).join('')}</div></div>`;
    } else if (V.type === 'net') {
      vis.innerHTML = `<svg class="netsvg" width="920" height="560" viewBox="0 0 920 560">${V.nodes.map((n, i) => `<line class="nl" x1="${X(n.x)}" y1="${n.y}" x2="460" y2="250" stroke="rgba(55,230,255,.55)" stroke-width="3" stroke-dasharray="3 14" stroke-linecap="round" opacity="0"/><circle class="pk" r="7" fill="#37e6ff" opacity="0"/>`).join('')}</svg>` +
        `<div class="hub">${LOGO}</div>` + V.nodes.map(n => `<div class="node" style="left:${X(n.x)}px;top:${n.y - 52}px">${ic(n.icon)}<span>${n.html}</span></div>`).join('');
    } else if (V.type === 'chain') {
      const n = V.nodes.length, xs = V.nodes.map((_, i) => 92 + i * (736 / (n - 1)));
      parts.xs = rtl ? xs.map(x => 920 - x) : xs;
      vis.innerHTML = `<svg class="chsvg" width="920" height="300" viewBox="0 0 920 300"><line x1="92" y1="60" x2="828" y2="60" stroke="rgba(55,230,255,.4)" stroke-width="2.5" stroke-dasharray="4 12" stroke-linecap="round"/><circle class="cp" r="9" fill="#37e6ff" cy="60" cx="0"/></svg>` +
        V.nodes.map((nd, i) => `<div class="org" style="left:${parts.xs[i]}px">${ic(nd.icon, V.logo === i ? 'hl' : '')}<span>${nd.html}</span></div>`).join('');
    } else if (V.type === 'callcard') {
      const who = w => `<div class="who">${ic(w.icon === 'logo' ? 'logo' : w.icon)}<span>${w.html}</span></div>`;
      vis.innerHTML = `<div class="card callc"><div class="cct">${V.title}</div><div class="ccrow">${who(V.a)}<div class="ccw"><svg viewBox="0 0 400 110" preserveAspectRatio="none" width="100%" height="110"></svg></div>${who(V.b)}</div>` +
        `<div class="cctags">${(V.tags || []).map(g => `<span class="tag ${g.cls || ''}">${g.html}</span>`).join('')}</div></div>`;
    } else if (V.type === 'code') {
      vis.innerHTML = `<div class="card codec"><div class="cbar"><i></i><i></i><i></i><span>${V.title || ''}</span></div>` +
        `<div class="clines">${V.lines.map(l => `<div class="cl"><span class="ct">${l}</span></div>`).join('')}</div>${V.note ? `<div class="cnote">${V.note}</div>` : ''}</div>`;
    } else if (V.type === 'chat') {
      vis.innerHTML = `<div class="card chatc"><div class="chead2">${V.title || ''}</div>${V.msgs.map(m => `<div class="msg ${m.who}"><div class="mb">${m.html}</div><div class="dots"><i></i><i></i><i></i></div></div>`).join('')}</div>`;
    } else if (V.type === 'lanes') {
      vis.innerHTML = `<div class="card lanec">${V.rows.map(r => `<div class="lrow">${ic(r.icon, 'lic')}<div class="lnm">${r.html}</div><span class="tag ${r.cls || ''}">${r.tag}</span></div>`).join('')}<div class="ill">${F.ill || 'Illustration'}</div></div>`;
    } else if (V.type === 'photo') {
      parts.W = 920; parts.H = V.h || 600;
      vis.innerHTML = `<div class="phc" style="width:${parts.W}px;height:${parts.H}px"><div class="phin"><img class="phimg" src="${V.src}" alt=""><div class="phov"></div></div><div class="scan"></div>` +
        (V.items || []).map(it => `<div class="phit" style="left:${it.x}px;top:${it.y}px">${ic(it.icon, 'sm')}</div>`).join('') + `</div>` +
        (V.tags ? `<div class="phtags">${V.tags.map(g => `<span class="tag ${g.cls || ''}">${g.html}</span>`).join('')}</div>` : '');
    }
    return { S, el, vis, parts };
  });

  // background grain and rings
  const g = $('#grain').getContext('2d'); const im = g.createImageData(1080, 1350);
  let sd = 11; const r = () => (sd = (sd * 9301 + 49297) % 233280) / 233280;
  for (let i = 0; i < im.data.length; i += 4) { const v = (r() * 255) | 0; im.data[i] = im.data[i + 1] = im.data[i + 2] = v; im.data[i + 3] = 255; }
  g.putImageData(im, 0, 0);
  const rings = $('#rings');
  rings.innerHTML = [150, 290, 430, 570, 710].map((rr, i) => `<circle cx="0" cy="700" r="${rr}" fill="none" stroke="rgba(55,230,255,${0.12 - i * 0.017})" stroke-width="1.5"/>`).join('');

  function vis(t, a, b, fi = .5, fo = .45) { if (t < a || t > b) return 0; return Math.min(eOut((t - a) / fi), eIO((b - t) / fo)); }
  function wave(svg, t, on, dirOut) {
    let s = '<line x1="0" y1="55" x2="400" y2="55" stroke="rgba(55,230,255,.35)" stroke-width="2" stroke-dasharray="3 10"/>';
    if (on) for (let i = 0; i < 26; i++) { const x = 30 + i * 13.5, k = dirOut ? i / 25 : 1 - i / 25;
      const h = 8 + 38 * Math.abs(Math.sin(t * 7 + i * 0.7)) * Math.sin(Math.PI * clamp(k));
      s += `<rect x="${x.toFixed(1)}" y="${(55 - h / 2).toFixed(1)}" width="7" height="${h.toFixed(1)}" rx="3.5" fill="#37e6ff" opacity="${(0.35 + 0.65 * Math.sin(Math.PI * k)).toFixed(2)}"/>`; }
    svg.innerHTML = s;
  }

  window.DUR = F.dur;
  const cuts = F.scenes.map(S => S.t0).concat([F.end]);
  window.SEGMENTS = cuts.map((c, i) => ['a' + (i + 1), i === 0 ? 0 : c, i < cuts.length - 1 ? cuts[i + 1] : F.dur]);

  window.seek = function (t) {
    $('#glow').style.left = (880 - 750 - 60 * Math.sin(t * 0.18)) + 'px';
    $('#glow').style.top = (600 - 750 + 40 * Math.cos(t * 0.15)) + 'px';
    rings.style.transform = `translateX(${(rtl ? 0 : 1080) + 10 * Math.sin(t * .3)}px)`;
    const endIn = ramp(t, F.end - 0.1, 0.55), ch = (1 - endIn) * eOut(ramp(t, 0, .4));
    $('#hdr').style.opacity = ch; $('#ftr').style.opacity = ch;
    // pill follows the scene (crossfade)
    let pill = F.pill; F.scenes.forEach(S => { if (S.pill && t >= S.t0) pill = S.pill; });
    const pe = $('#pill'); if (pe.dataset.v !== pill) { pe.innerHTML = pill; pe.dataset.v = pill; }
    built.forEach(({ S, el, vis: vEl, parts }) => {
      const a = vis(t, S.t0, S.t1); el.style.opacity = a;
      if (a <= 0) return;
      const t0 = S.t0;
      rise(el.querySelector('.kicker'), eOut(ramp(t, t0 + 0.2, .6)));
      rise(el.querySelector('.h'), eOut(ramp(t, t0 + 0.35, .7)), 32);
      const sub = el.querySelector('.sub'); if (sub) rise(sub, eOut(ramp(t, t0 + 0.8, .7)), 20);
      const V = S.vis;
      if (V.type === 'ripple') {
        pop(vEl.querySelector('.core'), ramp(t, t0 + 0.7, .6));
        vEl.querySelectorAll('.rp').forEach((rp, k) => { const p = ((t - t0) * 0.6 + k / 3) % 1; const rr = 130 + p * 170;
          rp.style.width = rp.style.height = 2 * rr + 'px'; rp.style.left = rp.style.top = -rr + 'px'; rp.style.opacity = t > t0 + 1.0 ? (1 - p) * 0.55 : 0; });
        const b = vEl.querySelector('.badge'); if (b) pop(b, ramp(t, t0 + (V.badge.at || 1.4), .45));
        const lb = vEl.querySelector('.rlabel'); if (lb) rise(lb, eOut(ramp(t, t0 + 1.2, .6)), 16);
        vEl.querySelectorAll('.rtags .tag').forEach((tg, k) => pop(tg, ramp(t, t0 + V.tags[k].at, .45)));
      } else if (V.type === 'steps') {
        rise(vEl.querySelector('.card'), eOut(ramp(t, t0 + 0.9, .7)), 50);
        const rows = vEl.querySelectorAll('.st'); let last = 0;
        rows.forEach((row, k) => { const at = t0 + V.items[k].at; const a2 = eOut(ramp(t, at, .5));
          row.style.opacity = a2; row.style.transform = `translateX(${(1 - a2) * (rtl ? 40 : -40)}px)`;
          const ok = row.querySelector('.ok'); pop(ok, ramp(t, at + 0.55, .4)); row.classList.toggle('done', t > at + 0.55); if (t > at) last = k; });
        const vl = vEl.querySelector('.vline'); vl.style.height = (Math.max(0, last) * 108 * eIO(ramp(t, t0 + V.items[0].at, (V.items[V.items.length - 1].at - V.items[0].at) || 1))) + 'px';
      } else if (V.type === 'net') {
        pop(vEl.querySelector('.hub'), ramp(t, t0 + 0.6, .6));
        vEl.querySelector('.hub').style.boxShadow = `0 0 ${70 + 30 * Math.sin(t * 3)}px rgba(55,230,255,${0.3 + 0.12 * Math.sin(t * 3)})`;
        const lines = vEl.querySelectorAll('.nl'), pks = vEl.querySelectorAll('.pk'), nodes = vEl.querySelectorAll('.node');
        V.nodes.forEach((n, i) => { const at = t0 + n.at; const a2 = ramp(t, at, .5);
          nodes[i].style.opacity = clamp(a2 * 1.6); nodes[i].style.transform = `scale(${0.7 + 0.3 * eBack(a2)})`;
          lines[i].setAttribute('opacity', (0.9 * eOut(ramp(t, at + 0.3, .5))).toFixed(3)); lines[i].setAttribute('stroke-dashoffset', (-t * 34).toFixed(1));
          const p = (((t - at - 0.6) * 0.75 + i * 0.37) % 1 + 1) % 1, on = t > at + 0.6, x = X(n.x);
          pks[i].setAttribute('cx', (x + (460 - x) * p).toFixed(1)); pks[i].setAttribute('cy', (n.y + (250 - n.y) * p).toFixed(1));
          pks[i].setAttribute('opacity', on ? (Math.sin(Math.PI * p) * 0.95).toFixed(3) : 0); });
      } else if (V.type === 'chain') {
        const orgs = vEl.querySelectorAll('.org');
        V.nodes.forEach((nd, k) => { const a2 = ramp(t, t0 + nd.at, .5); orgs[k].style.opacity = clamp(a2 * 1.6); orgs[k].style.transform = `scale(${0.7 + 0.3 * eBack(a2)})`; });
        const svg = vEl.querySelector('.chsvg'); svg.style.opacity = eOut(ramp(t, t0 + 0.8, .8));
        const span = (V.packet || [t0 + 1.2, S.t1 - 0.6]); const p = eIO(ramp(t, span[0], span[1] - span[0]));
        const xs = parts.xs, x = xs[0] + (xs[xs.length - 1] - xs[0]) * p;
        const cp = svg.querySelector('.cp'); cp.setAttribute('cx', x.toFixed(1)); cp.setAttribute('opacity', t > span[0] ? 0.95 : 0);
        orgs.forEach((o, k) => o.classList.toggle('hit', (rtl ? x <= xs[k] + 2 : x >= xs[k] - 2) && t > span[0]));
      } else if (V.type === 'callcard') {
        rise(vEl.querySelector('.card'), eOut(ramp(t, t0 + 0.9, .7)), 50);
        wave(vEl.querySelector('.ccw svg'), t, t > t0 + 1.4, V.dir !== 'in');
        vEl.querySelectorAll('.cctags .tag').forEach((tg, k) => pop(tg, ramp(t, t0 + V.tags[k].at, .45)));
      } else if (V.type === 'code') {
        rise(vEl.querySelector('.card'), eOut(ramp(t, t0 + 0.7, .7)), 50);
        const ls = vEl.querySelectorAll('.cl'); let cur = -1;
        ls.forEach((l, k) => { const a0 = t0 + V.at + k * V.step, p = clamp((t - a0) / (V.step * 0.8));
          const ct = l.querySelector('.ct'); if (!l.dataset.w) { ct.style.maxWidth = 'none'; l.dataset.w = ct.scrollWidth; }
          ct.style.maxWidth = (p * +l.dataset.w).toFixed(1) + 'px'; l.style.opacity = t >= a0 ? 1 : 0;
          if (t >= a0 && p < 1) cur = k; l.classList.toggle('cur', t >= a0 && (p < 1 || (k === ls.length - 1 && Math.floor(t * 2.5) % 2 === 0))); });
        const nt = vEl.querySelector('.cnote'); if (nt) nt.style.opacity = eOut(ramp(t, t0 + V.at + ls.length * V.step, .6));
      } else if (V.type === 'chat') {
        rise(vEl.querySelector('.card'), eOut(ramp(t, t0 + 0.7, .7)), 50);
        vEl.querySelectorAll('.msg').forEach((m, k) => { const at = t0 + V.msgs[k].at, typing = V.msgs[k].who === 'ai' ? 0.9 : 0;
          const a2 = eOut(ramp(t, at - typing, .4)); m.style.opacity = a2; m.style.transform = `translateY(${(1 - a2) * 20}px)`;
          const showText = t >= at; m.querySelector('.mb').style.display = showText ? 'block' : 'none'; m.querySelector('.dots').style.display = showText ? 'none' : 'flex';
          m.querySelectorAll('.dots i').forEach((d, j) => { d.style.opacity = 0.35 + 0.65 * Math.max(0, Math.sin(t * 7 - j * 0.9)); }); });
      } else if (V.type === 'photo') {
        if (!parts.ok) { const img = vEl.querySelector('.phimg');
          if (img.naturalWidth) { const iw = img.naturalWidth, ih = img.naturalHeight, s2 = Math.max(parts.W / iw, parts.H / ih), dw = iw * s2, dh = ih * s2;
            const inn = vEl.querySelector('.phin'); inn.style.width = dw + 'px'; inn.style.height = dh + 'px';
            inn.style.left = ((parts.W - dw) * (V.fx ?? 0.5)) + 'px'; inn.style.top = ((parts.H - dh) * (V.fy ?? 0.5)) + 'px';
            vEl.querySelector('.phov').innerHTML = (V.boxes || []).map(bx => `<div class="dbox" style="left:${bx.b[0] * 100}%;top:${bx.b[1] * 100}%;width:${(bx.b[2] - bx.b[0]) * 100}%;height:${(bx.b[3] - bx.b[1]) * 100}%"><span class="dl ${bx.lp === 'b' ? 'lb' : ''}">${bx.label}</span></div>`).join('');
            parts.ok = true; } }
        rise(vEl.querySelector('.phc'), eOut(ramp(t, t0 + 0.5, .7)), 40);
        const k = clamp((t - t0) / (S.t1 - t0)), inn = vEl.querySelector('.phin');
        inn.style.transformOrigin = `${(V.zx ?? 0.5) * 100}% ${(V.zy ?? 0.5) * 100}%`; inn.style.transform = `scale(${(1 + (V.zoom ?? 0.07) * eIO(k)).toFixed(4)})`;
        const sc = vEl.querySelector('.scan'), sp = ramp(t, t0 + 0.9, 1.5); sc.style.top = (sp * (parts.H + 120)) + 'px'; sc.style.opacity = (sp > 0 && sp < 1) ? (0.9 * Math.sin(Math.PI * sp)).toFixed(3) : 0;
        vEl.querySelectorAll('.dbox').forEach((bx, i) => { const a2 = ramp(t, t0 + V.boxes[i].at, .45); bx.style.opacity = clamp(a2 * 1.5); bx.style.transform = `scale(${(1.18 - 0.18 * eOut(a2)).toFixed(4)})`; });
        vEl.querySelectorAll('.phit').forEach((it, i) => { pop(it, ramp(t, t0 + V.items[i].at, .5)); it.style.marginTop = (7 * Math.sin(t * 2.2 + i * 1.7)).toFixed(1) + 'px'; });
        vEl.querySelectorAll('.phtags .tag').forEach((tg, i) => pop(tg, ramp(t, t0 + V.tags[i].at, .45)));
      } else if (V.type === 'lanes') {
        rise(vEl.querySelector('.card'), eOut(ramp(t, t0 + 0.9, .7)), 50);
        vEl.querySelectorAll('.lrow').forEach((row, k) => { const a2 = eOut(ramp(t, t0 + V.rows[k].at, .5)); row.style.opacity = a2;
          pop(row.querySelector('.tag'), ramp(t, t0 + V.rows[k].at + 0.5, .45)); });
      }
    });
    const e = ramp(t, F.end, .9);
    $('#endc').style.opacity = eOut(e);
    $('#endc img').style.transform = `scale(${0.86 + 0.14 * eBack(e)})`;
    rise($('#endc .sl'), eOut(ramp(t, F.end + 0.55, .6)), 20);
    $('#endc .ul').style.opacity = eOut(ramp(t, F.end + 0.85, .6));
  };
  document.fonts.ready.then(() => {
    const imgs = [...document.images];
    Promise.all(imgs.map(i => i.complete ? 1 : new Promise(r2 => { i.onload = r2; i.onerror = r2; }))).then(() => { window.seek(0); window.READY = true; });
  });
})();
