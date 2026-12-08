// Timeline for one episode of «المدرسة في عصر الذكاء الاصطناعي».
// EP = {n, title, closing, scenes:[{text, vis, dur, args, wt?}]}; body class = f916 | f45 | f169.
(function () {
  const FMT = document.body.className.trim();
  const T_TITLE = 2.2, T_END = 3.4, XF = 0.4;
  const clamp = (v, a = 0, b = 1) => Math.max(a, Math.min(b, v));
  const ease = x => (x < .5 ? 4 * x * x * x : 1 - Math.pow(-2 * x + 2, 3) / 2);
  const strip = s => s.replace(/[ً-ْٰ]/g, "");

  let tt = T_TITLE;
  const SC = EP.scenes.map((s, i) => { const o = Object.assign({}, s, { i, s0: tt, s1: tt + s.dur }); tt += s.dur; return o; });
  const DUR = tt + T_END;
  const pad = n => String(n).padStart(2, "0");
  window.DUR = DUR;
  window.SEGMENTS = [["a00", 0, T_TITLE]].concat(SC.map((s, i) => ["a" + pad(i + 1), s.s0, s.s1]), [["a" + pad(SC.length + 1), tt, DUR]]);
  window.TIMELINE = { title: T_TITLE, end: T_END, scenes: SC.map(s => [s.s0, s.s1]) };

  // captions: words, with [[...]] marking teal words
  SC.forEach(s => {
    const parts = []; let hl = false;
    strip(s.text).split(/(\[\[|\]\])/).forEach(seg => {
      if (seg === "[[") { hl = true; return; } if (seg === "]]") { hl = false; return; }
      seg.split(/\s+/).filter(Boolean).forEach(w => {
        if (/^[.،؟!:…]+$/.test(w) && parts.length) parts[parts.length - 1].w += w;   // stray punctuation joins the word before it
        else parts.push({ w, hl });
      });
    });
    s.words = parts;
    const n = parts.length, usable = Math.max(.8, s.dur - .55);
    s.wt = s.wt || parts.map((_, i) => .12 + (i / n) * usable * .94);
  });
  window.wordTime = (scene, i) => SC[scene].wt[Math.min(i, SC[scene].wt.length - 1)];

  // title
  const m = strip(EP.title).split("…");
  document.getElementById("ttep").textContent = "الحلقة " + EP.n;
  document.getElementById("ttt").innerHTML = m.length > 1 ? `${m[0].replace(/\[\[|\]\]/g, "")}…<br><span class="a">${m[1].replace(/\[\[|\]\]/g, "")}</span>`
    : m[0].replace(/\[\[(.+?)\]\]/g, '<span class="a">$1</span>');
  document.getElementById("pill").innerHTML = `المدرسة في عصر الذكاء الاصطناعي · <b>${EP.n}</b>`;
  document.getElementById("endsl").textContent = strip(EP.closing);

  const vis = document.getElementById("vis"), cap = document.getElementById("captx"), bg = document.getElementById("bg");
  const stage = document.getElementById("stage");
  const W = stage.offsetWidth, H = stage.offsetHeight;
  const boxes = SC.map(s => {
    const d = document.createElement("div"); d.className = "sc"; vis.appendChild(d);
    if (s.args && s.args.photo) {
      const f = s.args.focus || [.5, .5];
      d.innerHTML = `<div class="phw"><img src="../../../academy/photos/${s.args.photo}.jpg" style="transform-origin:${f[0] * 100}% ${f[1] * 100}%"></div><div class="ov"></div>`;
    }
    return d;
  });
  let capFor = -1;

  function drawBg(t) {
    let s = `<defs><radialGradient id="g1" cx="80%" cy="12%" r="60%"><stop offset="0" stop-color="#2EE6C5" stop-opacity=".20"/><stop offset="1" stop-color="#2EE6C5" stop-opacity="0"/></radialGradient>
      <radialGradient id="g2" cx="12%" cy="92%" r="55%"><stop offset="0" stop-color="#FFB547" stop-opacity=".13"/><stop offset="1" stop-color="#FFB547" stop-opacity="0"/></radialGradient>
      <pattern id="gr" width="60" height="60" patternUnits="userSpaceOnUse"><path d="M60 0H0V60" fill="none" stroke="#7FF2DD" stroke-opacity=".05" stroke-width="1"/></pattern></defs>
      <rect width="${W}" height="${H}" fill="url(#gr)"/><rect width="${W}" height="${H}" fill="url(#g1)"/><rect width="${W}" height="${H}" fill="url(#g2)"/>`;
    // drifting particles
    for (let i = 0; i < 46; i++) {
      const sx = (i * 397.3) % W, sy = (i * 263.7) % H, sp = 6 + (i % 7) * 3;
      const y = (sy - t * sp + H * 4) % H, x = sx + Math.sin(t * .4 + i) * 12;
      const r = 1.2 + (i % 4) * .7, a = .25 + ((i * 37) % 50) / 100;
      s += `<circle cx="${x.toFixed(1)}" cy="${y.toFixed(1)}" r="${r}" fill="${i % 5 ? "#BFFCEF" : "#FFD79A"}" opacity="${a.toFixed(2)}"/>`;
    }
    bg.setAttribute("viewBox", `0 0 ${W} ${H}`);
    bg.innerHTML = s;
  }

  function setCaption(si, lt) {
    const s = SC[si];
    if (capFor !== si) {
      cap.innerHTML = s.words.map(o => `<span class="w${o.hl ? " hl" : ""}">${o.w}</span>`).join(" ");
      capFor = si;
    }
    const ws = cap.querySelectorAll(".w");
    ws.forEach((el, i) => el.classList.toggle("on", lt >= s.wt[i]));
  }

  window.seek = function (t) {
    drawBg(t);
    // title card
    const ti = document.getElementById("title");
    const tIn = ease(clamp(t / .5)), tOut = 1 - ease(clamp((t - (T_TITLE - .35)) / .35));
    ti.style.opacity = Math.min(tIn, tOut);
    ti.style.transform = `translateY(${(1 - tIn) * 40}px) scale(${.96 + .04 * tIn})`;
    // scenes
    let capScene = -1;
    SC.forEach((s, i) => {
      const a = ease(clamp((t - s.s0 + .05) / XF)) * (1 - ease(clamp((t - s.s1 + .05) / XF)));
      const box = boxes[i];
      if (a <= 0.001) { box.style.opacity = 0; return; }
      const lt = t - s.s0, p = clamp(lt / s.dur);
      box.style.opacity = a;
      box.style.transform = `scale(${.965 + .035 * ease(clamp((t - s.s0) / .6))})`;
      const ctx = { i, wt: k => s.wt[Math.min(k, s.wt.length - 1)], fmt: FMT };
      const svg = `<svg class="v" viewBox="0 0 900 900">${SCENES[s.vis](lt, p, s.dur, s.args || {}, ctx)}</svg>`;
      if (s.args && s.args.photo) {
        box.querySelector(".ov").innerHTML = svg;
        box.querySelector(".phw img").style.transform = `scale(${(1.04 + .12 * ez(p)).toFixed(4)})`;
      } else box.innerHTML = svg;
      if (t >= s.s0 - .05 && t < s.s1 - .05) capScene = i;
    });
    const capEl = document.getElementById("cap");
    if (capScene >= 0) {
      const s = SC[capScene], lt = t - s.s0;
      setCaption(capScene, lt);
      const ci = ease(clamp(lt / .3)), co = 1 - ease(clamp((t - s.s1 + .3) / .25));
      capEl.style.opacity = Math.min(ci, co);
    } else capEl.style.opacity = 0;
    // header, progress
    const main = clamp((t - T_TITLE) / (DUR - T_END - T_TITLE));
    document.getElementById("progi").style.width = (main * 100).toFixed(2) + "%";
    document.getElementById("hdr").style.opacity = 1 - ease(clamp((t - (DUR - T_END)) / .4));
    // end card
    const e = ease(clamp((t - (DUR - T_END)) / .45));
    const en = document.getElementById("end");
    en.style.opacity = e;
    en.style.transform = `scale(${1.04 - .04 * e})`;
  };

  document.fonts.ready.then(() => {
    const imgs = [...document.images];
    Promise.all(imgs.map(im => im.complete ? 1 : new Promise(r => { im.onload = im.onerror = r; }))).then(() => {
      window.seek(0);
      window.READY = true;
    });
  });
})();
