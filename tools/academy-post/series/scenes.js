// Scene illustrations for «المدرسة في عصر الذكاء الاصطناعي». Each scene is f(lt, p, dur, args, ctx) -> SVG markup
// for a 900x900 viewBox. lt = seconds into the scene, p = 0..1, ctx.wt(k) = second at which caption word k lights up.
const TEAL = "#2EE6C5", MINT = "#7FF2DD", AMBER = "#FFB547", SKY = "#6EC8FF", INK = "#F2F5FA", MUTED = "#A9B6D3", RED = "#FF6B6B", GREEN = "#59D98E";
const cl = (v, a = 0, b = 1) => Math.max(a, Math.min(b, v));
const ez = x => (x < .5 ? 4 * x * x * x : 1 - Math.pow(-2 * x + 2, 3) / 2);
const back = x => { const c1 = 1.70158, c3 = c1 + 1; return 1 + c3 * Math.pow(x - 1, 3) + c1 * Math.pow(x - 1, 2); };
const at = (lt, t0, d = .45) => cl((lt - t0) / d);                 // 0..1 ramp starting at t0
const pop = (lt, t0, d = .5) => { const x = at(lt, t0, d); return x <= 0 ? 0 : back(x); };

function ic(name, x, y, s, color = INK, sw = 2) {
  return ICON[name].replace("<svg", `<svg x="${(x - s / 2).toFixed(1)}" y="${(y - s / 2).toFixed(1)}" width="${s}" height="${s}" style="color:${color};stroke-width:${sw}" `);
}
function txt(x, y, s, size = 34, color = INK, weight = 700, anchor = "middle") {
  return `<text x="${x}" y="${y}" font-family="Readex" font-size="${size}" font-weight="${weight}" fill="${color}" text-anchor="${anchor}" direction="rtl">${s}</text>`;
}
function glow(x, y, r, color, a = .35) {
  return `<circle cx="${x}" cy="${y}" r="${r}" fill="${color}" opacity="${a}" filter="url(#blur)"/>`;
}
const DEFS = `<defs><filter id="blur" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="28"/></filter>
  <filter id="soft" x="-30%" y="-30%" width="160%" height="160%"><feGaussianBlur stdDeviation="6" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>
  <linearGradient id="scr" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#16306A"/><stop offset="1" stop-color="#0B1838"/></linearGradient></defs>`;

// a round badge with an icon, scaled by k (0..1+)
function badge(x, y, r, name, color, k = 1, label = "", lcol = INK) {
  if (k <= 0) return "";
  const rr = r * k;
  return `<g opacity="${cl(k * 1.4)}">${glow(x, y, rr * 1.15, color, .28)}
    <circle cx="${x}" cy="${y}" r="${rr}" fill="#0E1E46" stroke="${color}" stroke-width="4"/>
    <circle cx="${x}" cy="${y}" r="${rr - 10}" fill="none" stroke="${color}" stroke-opacity=".35" stroke-width="2"/>
    ${ic(name, x, y, rr * .95, color, 2)}
    ${label ? txt(x, y + rr + 50, label, 36, lcol) : ""}</g>`;
}
function ring(x, y, r, color, lt, speed = 20, dash = "6 14", a = .5) {
  return `<circle cx="${x}" cy="${y}" r="${r}" fill="none" stroke="${color}" stroke-opacity="${a}" stroke-width="2" stroke-dasharray="${dash}" transform="rotate(${(lt * speed) % 360} ${x} ${y})"/>`;
}
function sparkles(lt, seed = 1, n = 9) {
  let s = "";
  for (let i = 0; i < n; i++) {
    const x = 60 + ((i * 277 + seed * 131) % 780), y = 60 + ((i * 433 + seed * 89) % 780);
    const k = .5 + .5 * Math.sin(lt * 2.2 + i * 1.7 + seed), sz = (8 + (i % 4) * 4) * (.6 + .4 * k);
    const c = i % 3 ? MINT : "#FFD79A";
    s += `<path d="M${x} ${y - sz} Q${x} ${y} ${x + sz} ${y} Q${x} ${y} ${x} ${y + sz} Q${x} ${y} ${x - sz} ${y} Q${x} ${y} ${x} ${y - sz}Z" fill="${c}" opacity="${(.35 + .6 * k).toFixed(2)}"/>`;
  }
  return s;
}
function flowDots(x1, y1, x2, y2, lt, n, color, speed = .6, r = 6, on = 1) {
  if (on <= 0) return "";
  let s = "";
  for (let i = 0; i < n; i++) {
    const f = ((lt * speed + i / n) % 1);
    s += `<circle cx="${x1 + (x2 - x1) * f}" cy="${y1 + (y2 - y1) * f}" r="${r}" fill="${color}" opacity="${(Math.sin(f * Math.PI) * on).toFixed(2)}"/>`;
  }
  return s;
}


// width of a text run in the page font (fonts are loaded before the first frame)
const _cv = document.createElement("canvas").getContext("2d");
function tw(t, size = 32, w = 700) { _cv.font = `${w} ${size}px Readex`; return _cv.measureText(t).width; }
// a pill with an optional icon on its right (reading side)
function chip(x, y, k, name, t, col = AMBER, fg = "#0B1530", size = 32) {
  if (k <= 0) return "";
  const iw = name ? size * 1.25 : 0, gap = name ? 16 : 0, W = tw(t, size) + iw + gap + 56, H = size * 2.2;
  return `<g transform="translate(${x.toFixed(1)} ${y.toFixed(1)}) scale(${k.toFixed(3)})"><rect x="${(-W / 2).toFixed(1)}" y="${-H / 2}" width="${W.toFixed(1)}" height="${H}" rx="${H / 2}" fill="${col}"/>` +
    (name ? ic(name, W / 2 - 28 - iw / 2, 0, iw, fg, 2.6) : "") + txt(-(iw + gap) / 2, size * .37, t, size, fg) + `</g>`;
}
// chips in one row, first one on the right
function chipRow(y, list, lt, ctx, size = 32, gap = 22) {
  const ws = list.map(o => tw(o.t, size) + (o.icon ? size * 1.25 + 16 : 0) + 56);
  let x = 450 + (ws.reduce((u, v) => u + v, 0) + gap * (list.length - 1)) / 2, s = "";
  list.forEach((o, i) => {
    const cx = x - ws[i] / 2; x -= ws[i] + gap;
    s += chip(cx, y, pop(lt, (o.at != null ? ctx.wt(o.at) : .4 + i * .4) - .1), o.icon, o.t, o.col || [TEAL, AMBER, SKY, GREEN][i % 4], "#0B1530", size);
  });
  return s;
}
function rays(x, y, r, col, lt, k = 1, n = 12) {
  if (k <= 0) return "";
  let s = `<g opacity="${(.75 * cl(k)).toFixed(2)}" transform="translate(${x.toFixed(1)} ${y.toFixed(1)}) rotate(${((lt * 22) % 360).toFixed(1)})">`;
  for (let i = 0; i < n; i++) {
    const q = i * 2 * Math.PI / n, r0 = r * (1 + .05 * Math.sin(lt * 5 + i)), r1 = r0 + r * (.22 + .12 * (i % 2)) * cl(k);
    s += `<line x1="${(r0 * Math.cos(q)).toFixed(1)}" y1="${(r0 * Math.sin(q)).toFixed(1)}" x2="${(r1 * Math.cos(q)).toFixed(1)}" y2="${(r1 * Math.sin(q)).toFixed(1)}" stroke="${col}" stroke-width="5" stroke-linecap="round"/>`;
  }
  return s + `</g>`;
}
const cueOr = (ctx, v, d) => (v != null ? ctx.wt(v) : d);
function lerpCol(c1, c2, t) {
  const h = c => [1, 3, 5].map(i => parseInt(c.slice(i, i + 2), 16)), A = h(c1), B = h(c2);
  return "#" + A.map((v, i) => Math.round(v + (B[i] - v) * cl(t)).toString(16).padStart(2, "0")).join("");
}
function confetti(lt, seed = 1, n = 16, k = 1) {
  if (k <= 0) return "";
  let s = "";
  for (let i = 0; i < n; i++) {
    const x = 80 + ((i * 211 + seed * 97) % 740), fall = (lt * (60 + (i % 5) * 18) + i * 53) % 900;
    const c = [TEAL, AMBER, SKY, MINT, GREEN][i % 5];
    s += `<rect x="${x + 18 * Math.sin(lt * 2 + i)}" y="${fall - 40}" width="14" height="8" rx="2" fill="${c}" opacity="${(.8 * k).toFixed(2)}" transform="rotate(${(lt * 120 + i * 40) % 360} ${x} ${fall - 36})"/>`;
  }
  return s;
}

const SCENES = {
  // students use AI every day: a phone in the middle, three uses pop around it on cue
  daily(lt, p, dur, a, ctx) {
    const k0 = pop(lt, 0), cues = (a.cues || [6, 8, 10]).map(c => ctx.wt(c));
    const B = a.items || [[700, 230, "smartphone", "الهاتف", TEAL], [720, 660, "book", "الواجبات", AMBER], [180, 450, "gamepad", "الألعاب", SKY]];
    let s = DEFS + glow(450, 450, 230, TEAL, .22) + ring(450, 450, 300, MINT, lt, 12) + ring(450, 450, 360, AMBER, lt, -8, "3 18", .35);
    B.forEach(([x, y, n, l, c], i) => {
      const k = pop(lt, cues[i] - .1), d = at(lt, cues[i] - .25, .5);
      if (d > 0) s += `<line x1="450" y1="450" x2="${450 + (x - 450) * d}" y2="${450 + (y - 450) * d}" stroke="${c}" stroke-width="3" stroke-dasharray="8 10" opacity=".7"/>` + flowDots(450, 450, x, y, lt, 3, c, .7, 6, d);
      s += badge(x, y, 92, n, c, k, l);
    });
    const ph = `<g transform="translate(450 450) scale(${k0}) translate(-450 -450)">
      <rect x="330" y="230" width="240" height="440" rx="42" fill="#0A1430" stroke="${TEAL}" stroke-width="5"/>
      <rect x="348" y="262" width="204" height="380" rx="26" fill="url(#scr)"/>
      <rect x="415" y="244" width="70" height="8" rx="4" fill="${MUTED}" opacity=".5"/>
      ${glow(450, 430, 90, TEAL, .35 + .15 * Math.sin(lt * 3))}
      ${ic("sparkles", 450, 410, 110, MINT, 1.8)}
      <text x="450" y="545" font-family="Grotesk" font-weight="700" font-size="64" fill="${INK}" text-anchor="middle">AI</text></g>`;
    let ex = "";
    if (a.extra) { const e = a.extra, ke = pop(lt, ctx.wt(e.at) - .15); ex = chip(450, 800, ke, e.icon, e.t, e.col || AMBER); }
    return s + ph + ex + sparkles(lt, 3, 8);
  },

  // using vs understanding: two cards, the second one wins
  question(lt, p, dur, a, ctx) {
    const c1 = ctx.wt(a.cues ? a.cues[0] : 4), c2 = ctx.wt(a.cues ? a.cues[1] : 7);
    const k1 = pop(lt, c1 - .3), k2 = pop(lt, c2 - .25), win = ez(at(lt, c2 + .2, .6));
    const card = (x, w, k, name, col, label, mark, markCol, dim) => k <= 0 ? "" : `<g transform="translate(${x} 450) scale(${k}) translate(${-x} -450)" opacity="${1 - .55 * dim}">
      <rect x="${x - w / 2}" y="250" width="${w}" height="400" rx="40" fill="#0E1E46" stroke="${col}" stroke-width="5"/>
      ${ic(name, x, 390, 130, col, 1.8)}${txt(x, 560, label, 46, INK)}
      <circle cx="${x + w / 2 - 30}" cy="270" r="46" fill="${markCol}"/>${mark}</g>`;
    const big = 1 - ez(at(lt, c1 - .5, .5));   // a big question mark holds the frame until the cards arrive
    let s = DEFS + glow(250, 450, 200 * win + 1, AMBER, .3 * win);
    if (big > 0) s += `<g opacity="${big}" transform="translate(450 450) scale(${.85 + .15 * pop(lt, 0) + .03 * Math.sin(lt * 4)})">${glow(0, 0, 230, AMBER, .3)}
      <circle r="220" fill="none" stroke="${AMBER}" stroke-width="4" stroke-dasharray="10 14" transform="rotate(${lt * 30})"/>
      <text x="0" y="110" font-family="Readex" font-weight="700" font-size="330" fill="${AMBER}" text-anchor="middle">؟</text></g>`;
    s += card(660, 320, k1, "pointer", MUTED, "يستخدمه", ic("check", 790, 270, 56, "#0B1530", 3.5), GREEN, win);
    const q = `<text x="${250 + 160 - 30}" y="292" font-family="Readex" font-weight="700" font-size="62" fill="#0B1530" text-anchor="middle">؟</text>`;
    s += card(250, 320, k2, "brain", AMBER, "يفهمه؟", q, AMBER, 0);
    if (win > 0) s += `<g opacity="${win}">${ring(250, 450, 250, AMBER, lt, 18, "10 12", .7)}</g>`;
    return s + sparkles(lt, 5, 6);
  },

  // how a computer learns from data, when it errs, how we verify
  learn(lt, p, dur, a, ctx) {
    const cd = ctx.wt(a.cues ? a.cues[0] : 6), ce = ctx.wt(a.cues ? a.cues[1] : 8), cv = ctx.wt(a.cues ? a.cues[2] : 10);
    const dOn = at(lt, cd - .4, .5), err = at(lt, ce - .1, .3), ver = at(lt, cv - .1, .4);
    const cols = [[600, [300, 450, 600]], [450, [240, 380, 520, 660]], [300, [330, 570]]];
    let s = DEFS;
    s += badge(770, 450, 82, "database", SKY, pop(lt, 0), "بيانات");
    // network
    const nodes = cols.map(([x, ys]) => ys.map(y => [x, y]));
    for (let c = 0; c < 2; c++) nodes[c].forEach(([x1, y1], i) => nodes[c + 1].forEach(([x2, y2], j) => {
      const act = .2 + .6 * dOn * (.5 + .5 * Math.sin(lt * 4 + i + j * 2 + c));
      s += `<line x1="${x1}" y1="${y1}" x2="${x2}" y2="${y2}" stroke="${TEAL}" stroke-width="2.4" opacity="${act.toFixed(2)}"/>`;
    }));
    const kN = pop(lt, .3);
    nodes.flat().forEach(([x, y], i) => s += `<circle cx="${x}" cy="${y}" r="${18 * kN}" fill="#0E1E46" stroke="${TEAL}" stroke-width="4"/><circle cx="${x}" cy="${y}" r="${7 * kN * (.6 + .4 * dOn * (.5 + .5 * Math.sin(lt * 5 + i)))}" fill="${MINT}"/>`);
    s += txt(450, 770, "نموذج", 36, MUTED, 600);
    s += flowDots(700, 450, 615, 450, lt, 4, SKY, .9, 7, dOn);
    s += flowDots(285, 450, 210, 450, lt, 3, err > 0 && ver < 1 ? RED : GREEN, .9, 7, dOn);
    // output: first right, then wrong, then checked
    const outCol = ver > 0 ? GREEN : (err > 0 ? RED : TEAL);
    s += badge(130, 450, 82, ver > 0 ? "check" : (err > 0 ? "x" : "sparkles"), outCol, pop(lt, .6), ver > 0 ? "تحقّقنا" : (err > 0 ? "خطأ!" : "نتيجة"), outCol);
    if (err > 0 && ver < 1) s += `<circle cx="130" cy="450" r="${100 + 40 * err}" fill="none" stroke="${RED}" stroke-width="4" opacity="${(1 - err) * .9 + .1}"/>`;
    if (ver > 0) s += `<g transform="translate(${130 + 70} ${450 - 80}) scale(${back(ver)})">${ic("search", 0, 0, 90, AMBER, 2.6)}</g>`;
    return s;
  },

  // not only for programmers: one coder lights, then every student
  everyone(lt, p, dur, a, ctx) {
    const cAll = ctx.wt(a.cues ? a.cues[0] : 5);
    let s = DEFS + glow(450, 450, 260, TEAL, .15);
    const xs = [180, 360, 540, 720], ys = [220, 420, 620];
    let i = 0;
    ys.forEach(y => xs.forEach(x => {
      const first = i === 5, k = first ? pop(lt, 0) : pop(lt, cAll - .2 + i * .05);
      const on = first ? 1 : k;
      const col = on > .5 ? (first ? AMBER : TEAL) : "#2A3A66";
      s += `<g transform="translate(${x} ${y}) scale(${.75 + .25 * cl(on)})"><circle r="68" fill="#0E1E46" stroke="${col}" stroke-width="4"/>${ic(first ? "code" : "user", 0, 0, 70, col, 2)}</g>`;
      if (on > .5) s += glow(x, y, 70, col, .18);
      i++;
    }));
    const kL = pop(lt, cAll + .2);
    if (kL > 0) s += `<g transform="translate(450 790) scale(${kL})"><rect x="-190" y="-50" width="380" height="84" rx="42" fill="${TEAL}"/>${txt(0, 6, "لكلّ طالب", 44, "#0B1530")}</g>`;
    return s + sparkles(lt, 7, 5);
  },

  // a real program photo (blurred) under AI overlays; the photo itself is an <img> layer set by film.js
  photo(lt, p, dur, a, ctx) {
    let s = DEFS + `<rect x="40" y="40" width="820" height="820" rx="40" fill="none" stroke="${TEAL}" stroke-width="5"/>`;
    const sy = 40 + ((lt * 260) % 820);
    s += `<rect x="40" y="${sy - 40}" width="820" height="40" fill="${TEAL}" opacity=".10"/><line x1="40" x2="860" y1="${sy}" y2="${sy}" stroke="${MINT}" stroke-width="3" opacity=".85"/>`;
    const z = 1.04 + .12 * ez(p), F = a.focus || [.5, .5];
    const zx = v => 40 + 820 * (F[0] + (v - F[0]) * z), zy = v => 40 + 820 * (F[1] + (v - F[1]) * z);
    (a.frames || []).forEach((f, i) => {
      const k = pop(lt, .4 + i * .5);
      if (k <= 0) return;
      const [x0, y0, x1, y1] = f.fbox, X = zx(x0), Y = zy(y0), Wd = zx(x1) - X, Ht = zy(y1) - Y, L = 34;
      const lw = tw(f.label, 30) + 56, ly = f.below ? Y + Ht + 40 : Y - 34;
      s += `<g opacity="${cl(k)}"><rect x="${X}" y="${Y}" width="${Wd}" height="${Ht}" rx="8" fill="${TEAL}" fill-opacity=".08" stroke="${TEAL}" stroke-width="2" stroke-dasharray="8 8"/>
        <path d="M${X} ${Y + L}V${Y}H${X + L} M${X + Wd - L} ${Y}H${X + Wd}V${Y + L} M${X + Wd} ${Y + Ht - L}V${Y + Ht}H${X + Wd - L} M${X + L} ${Y + Ht}H${X}V${Y + Ht - L}" fill="none" stroke="${MINT}" stroke-width="6" stroke-linecap="round"/>
        <g transform="translate(${X + Wd / 2} ${ly})"><rect x="${-lw / 2}" y="-30" width="${lw}" height="56" rx="14" fill="#06102A" stroke="${TEAL}" stroke-width="2.5"/>${txt(0, 9, f.label, 30, INK)}</g></g>`;
    });
    (a.chips || []).forEach((c, i) => {
      const k = pop(lt, ctx.wt(c.at || 0) - .1);
      if (k <= 0) return;
      s += chip(c.x, c.y, k, c.icon, c.t, c.col || AMBER);
    });
    return s;
  },

  // the Academy: logo in orbiting rings
  brand(lt, p, dur, a, ctx) {
    const k = pop(lt, 0, .6);
    let s = DEFS + glow(450, 450, 260, TEAL, .28) + ring(450, 450, 230, MINT, lt, 20, "4 10", .7) + ring(450, 450, 300, AMBER, lt, -14, "2 16", .5) + ring(450, 450, 370, SKY, lt, 9, "14 22", .35);
    s += `<g transform="translate(450 450) scale(${k})"><rect x="-150" y="-150" width="300" height="300" rx="70" fill="#000C7C" stroke="${TEAL}" stroke-width="5"/>
      <image href="../logo.png" x="-138" y="-138" width="276" height="276"/></g>`;
    const orb = a.orb || ["bot", "cpu", "lightbulb", "rocket", "code", "sparkles"];
    orb.forEach((n, i) => {
      const ang = (lt * 18 + i * 60) * Math.PI / 180, r = 300, kk = pop(lt, .3 + i * .12);
      const x = 450 + r * Math.cos(ang), y = 450 + r * Math.sin(ang);
      if (kk > 0) s += `<g transform="translate(${x} ${y}) scale(${kk})"><circle r="44" fill="#0E1E46" stroke="${i % 2 ? AMBER : TEAL}" stroke-width="3"/>${ic(n, 0, 0, 46, i % 2 ? AMBER : TEAL, 2)}</g>`;
    });
    return s + sparkles(lt, 9, 7);
  },

  // N badges popping on cue words; optional hub in the middle with links to each
  cards(lt, p, dur, a, ctx) {
    const it = a.items || [], n = it.length, hub = a.hub;
    const L = a.pos || (hub ? { 2: [[700, 450], [200, 450]], 3: [[450, 150], [720, 620], [180, 620]], 4: [[450, 140], [740, 450], [450, 735], [160, 450]] }
      : { 2: [[640, 420], [260, 420]], 3: [[450, 230], [690, 590], [210, 590]], 4: [[650, 255], [250, 255], [650, 625], [250, 625]] })[n];
    const R = a.r || (n >= 4 ? (hub ? 80 : 92) : 100);
    let s = DEFS + glow(450, 450, 280, a.glow || TEAL, .14);
    if (hub) s += ring(450, 450, 175, MINT, lt, 14, "4 12", .45);
    const burst = a.burstAt != null ? at(lt, ctx.wt(a.burstAt) - .1, .7) : 0;
    it.forEach((o, i) => {
      const [x, y] = L[i], c = o.col || [TEAL, AMBER, SKY, GREEN][i % 4];
      const cue = cueOr(ctx, o.at, .35 + i * .55), k = pop(lt, cue - .15);
      if (hub) {
        const d = at(lt, cue - .35, .4);
        if (d > 0) s += `<line x1="450" y1="450" x2="${450 + (x - 450) * d}" y2="${450 + (y - 450) * d}" stroke="${c}" stroke-width="3" stroke-dasharray="8 10" opacity=".6"/>` + flowDots(450, 450, x, y, lt, 3, c, .7, 6, d);
      }
      if (burst > 0 && k > 0) s += rays(x, y, R * 1.3, c, lt, burst);
      s += badge(x, y, R, o.icon, c, k, o.label || "", INK);
    });
    if (hub) s += badge(450, 450, a.hubR || 112, hub, a.hubCol || TEAL, pop(lt, 0), "", INK);
    return s + sparkles(lt, a.seed || 11, 6);
  },

  // a centre figure with tools orbiting it; optional stamp (e.g. «لا») first
  hub(lt, p, dur, a, ctx) {
    const it = a.items || [], n = it.length, R = a.R || (a.label ? 320 : 300), c0 = a.col || TEAL;
    let s = DEFS + glow(450, 450, 250, c0, .22) + ring(450, 450, R, MINT, lt, 10, "4 12", .4) + ring(450, 450, R + 70, AMBER, lt, -7, "2 18", .28);
    it.forEach((o, i) => {
      const ang = ((a.a0 ?? -90) + i * 360 / n + lt * (a.spin ?? 6)) * Math.PI / 180;
      const x = 450 + R * Math.cos(ang), y = 450 + R * Math.sin(ang);
      const k = pop(lt, cueOr(ctx, o.at, .5) - .15 + i * (a.stagger || 0)), c = o.col || (i % 2 ? AMBER : TEAL);
      if (k <= 0) return;
      s += flowDots(x, y, 450, 450, lt, 2, c, .55, 5, cl(k));
      s += `<g transform="translate(${x.toFixed(1)} ${y.toFixed(1)}) scale(${k.toFixed(3)})"><circle r="62" fill="#0E1E46" stroke="${c}" stroke-width="3.5"/>${ic(o.icon, 0, 0, 60, c, 2)}</g>`;
    });
    const kc = pop(lt, 0, .55);
    s += `<g transform="translate(450 450) scale(${kc.toFixed(3)})">${glow(0, 0, 150, c0, .3)}<circle r="135" fill="#0E1E46" stroke="${c0}" stroke-width="5"/><circle r="120" fill="none" stroke="${c0}" stroke-opacity=".35" stroke-width="2"/>${ic(a.center || "teacher", 0, 0, 140, c0, 1.8)}</g>`;
    if (a.label) s += chip(450, 450 + 192, pop(lt, cueOr(ctx, a.labelAt, .6) - .1), a.labelIcon || null, a.label, c0);
    const st = a.stamp;
    if (st) {
      const t0 = cueOr(ctx, st.at, .1), kS = pop(lt, t0 - .1, .35), out = at(lt, t0 + (st.hold || 1.1), .35);
      if (kS > 0 && out < 1) s += `<g opacity="${(1 - out).toFixed(2)}" transform="translate(450 450) rotate(-8) scale(${kS.toFixed(3)})"><rect x="-170" y="-110" width="340" height="200" rx="34" fill="${st.col || RED}"/><text x="0" y="45" font-family="Readex" font-weight="700" font-size="150" fill="#fff" text-anchor="middle">${st.t}</text></g>`;
    }
    return s + sparkles(lt, a.seed || 21, 6);
  },

  // two cards; the winner glows (first item sits on the right)
  versus(lt, p, dur, a, ctx) {
    const [A, B] = a.items, cA = cueOr(ctx, A.at, .25), cB = cueOr(ctx, B.at, Math.max(cA + 1, dur * .45));
    const kA = pop(lt, cA - .3), kB = pop(lt, cB - .25), wi = a.win ?? 1;
    const win = ez(at(lt, cueOr(ctx, a.winAt, wi ? cB : cA) + .25, .6));
    const xA = 660, xB = 250, W = (wi ? B : A);
    const card = (x, k, o, isWin) => k <= 0 ? "" : `<g transform="translate(${x} 450) scale(${k.toFixed(3)}) translate(${-x} -450)" opacity="${(1 - (isWin ? 0 : .55 * win)).toFixed(2)}">
      <rect x="${x - 160}" y="250" width="320" height="400" rx="40" fill="#0E1E46" stroke="${o.col || MUTED}" stroke-width="5"/>
      ${ic(o.icon, x, 390, 130, o.col || MUTED, 1.8)}${txt(x, 560, o.label, 46, INK)}
      ${isWin && win > 0 ? `<g transform="translate(${x + 130} 270) scale(${back(cl(win)).toFixed(3)})"><circle r="46" fill="${GREEN}"/>${ic(a.mark || "check", 0, 0, 56, "#0B1530", 3.5)}</g>` : ""}</g>`;
    let s = DEFS + glow(wi ? xB : xA, 450, 200 * win + 1, W.col || AMBER, .3 * win);
    s += card(xA, kA, A, wi === 0) + card(xB, kB, B, wi === 1);
    if (a.arrow && kB > 0) {
      const d = cl(kB);
      s += `<g transform="translate(455 450) scale(${d.toFixed(3)})"><circle r="38" fill="${W.col || AMBER}"/><path d="M12 -16 L-10 0 L12 16" fill="none" stroke="#0B1530" stroke-width="7" stroke-linecap="round" stroke-linejoin="round"/></g>`;
    }
    if (win > 0) s += `<g opacity="${win.toFixed(2)}">${ring(wi ? xB : xA, 450, 250, W.col || AMBER, lt, 18, "10 12", .7)}</g>`;
    return s + sparkles(lt, a.seed || 5, 6);
  },

  // a giant word or question mark (it can change on cue) with icons orbiting
  bigq(lt, p, dur, a, ctx) {
    const c0 = a.col || AMBER, G = a.glyphs || [{ t: a.glyph || "؟" }];
    let s = DEFS + glow(450, 450, 260, c0, .24) + ring(450, 450, 250, c0, lt, 26, "10 14", .6) + ring(450, 450, 320, MINT, lt, -12, "3 16", .35);
    G.forEach((g, i) => {
      const t0 = cueOr(ctx, g.at, 0) - .15, t1 = i + 1 < G.length ? ctx.wt(G[i + 1].at) - .15 : 1e9;
      const kin = pop(lt, t0, .5), kout = at(lt, t1, .3);
      if (kin <= 0 || kout >= 1) return;
      const col = g.col || c0, sz = g.size || (g.t.length > 2 ? 210 : 330);
      s += `<g opacity="${(cl(kin * 1.3) * (1 - kout)).toFixed(2)}" transform="translate(450 450) scale(${((.85 + .15 * kin) * (1 + .025 * Math.sin(lt * 4)) * (1 + .3 * kout)).toFixed(3)})"><text x="0" y="${(sz * (g.t.length > 2 ? .28 : .33)).toFixed(0)}" font-family="Readex" font-weight="700" font-size="${sz}" fill="${col}" text-anchor="middle">${g.t}</text></g>`;
    });
    (a.icons || []).forEach((nm, i, arr) => {
      const ang = (-90 + i * 360 / arr.length + lt * 10) * Math.PI / 180, R = 330, x = 450 + R * Math.cos(ang), y = 450 + R * Math.sin(ang), k = pop(lt, .3 + i * .18);
      const c = i % 2 ? TEAL : c0;
      if (k > 0) s += `<g transform="translate(${x.toFixed(1)} ${y.toFixed(1)}) scale(${k.toFixed(3)})"><circle r="46" fill="#0E1E46" stroke="${c}" stroke-width="3"/>${ic(nm, 0, 0, 46, c, 2)}</g>`;
    });
    return s + sparkles(lt, a.seed || 13, 7);
  },

  // a cycle (build, fail, try again, succeed) with a comet running right-to-left over the top
  loop(lt, p, dur, a, ctx) {
    const N = a.nodes, n = N.length, R = 280, sp = a.speed || .3;
    const angOf = i => (-90 - i * 360 / n) * Math.PI / 180;
    let s = DEFS + glow(450, 450, 230, TEAL, .16);
    const k0 = at(lt, .15, .6);
    s += `<circle cx="450" cy="450" r="${R}" fill="none" stroke="${MINT}" stroke-opacity="${(.18 * k0).toFixed(2)}" stroke-width="12"/>`;
    for (let j = 0; j < 16; j++) {
      const th = (-90 - (lt * sp * 360 - j * 4)) * Math.PI / 180;
      s += `<circle cx="${(450 + R * Math.cos(th)).toFixed(1)}" cy="${(450 + R * Math.sin(th)).toFixed(1)}" r="${(12 - j * .65).toFixed(1)}" fill="${MINT}" opacity="${((1 - j / 16) * k0).toFixed(2)}"/>`;
    }
    for (let i = 0; i < n; i++) {
      const th = angOf(i + .5), x = 450 + R * Math.cos(th), y = 450 + R * Math.sin(th), deg = th * 180 / Math.PI - 90;
      s += `<path d="M-12 -13 L10 0 L-12 13" transform="translate(${x.toFixed(1)} ${y.toFixed(1)}) rotate(${deg.toFixed(1)})" fill="none" stroke="${MINT}" stroke-width="6" stroke-linecap="round" stroke-linejoin="round" opacity="${(.7 * k0).toFixed(2)}"/>`;
    }
    // centre: an icon that can change on cue
    const C = a.center || [{ icon: "refresh", col: TEAL }];
    C.forEach((c, i) => {
      const t0 = cueOr(ctx, c.at, 0), t1 = i + 1 < C.length ? cueOr(ctx, C[i + 1].at, 1e9) : 1e9;
      const kin = pop(lt, t0 - .1, .5), kout = at(lt, t1 - .15, .3);
      if (kin <= 0 || kout >= 1) return;
      const col = c.col || TEAL;
      s += `<g opacity="${(1 - kout).toFixed(2)}" transform="translate(450 450) scale(${(kin * (1 - .2 * kout)).toFixed(3)})">${glow(0, 0, 120, col, .25)}<circle r="118" fill="#0E1E46" stroke="${col}" stroke-width="5"/>
        <g transform="rotate(${c.spin ? (lt * 40) % 360 : 0})">${ic(c.icon, 0, 0, 120, col, 1.8)}</g></g>`;
      if (c.cross && kin > .5) s += `<line x1="370" y1="370" x2="530" y2="530" stroke="${RED}" stroke-width="12" stroke-linecap="round" opacity="${(1 - kout).toFixed(2)}"/>`;
    });
    N.forEach((o, i) => {
      const th = angOf(i), x = 450 + R * Math.cos(th), y = 450 + R * Math.sin(th);
      const cue = cueOr(ctx, o.at, .3 + i * .5), k = pop(lt, cue - .15), c = o.col || TEAL, fl = at(lt, cue - .15, .6);
      if (k > 0 && fl < 1) s += `<circle cx="${x.toFixed(1)}" cy="${y.toFixed(1)}" r="${(92 + 50 * fl).toFixed(1)}" fill="none" stroke="${c}" stroke-width="4" opacity="${(1 - fl).toFixed(2)}"/>`;
      s += badge(x, y, 82, o.icon, c, k, "", INK);
      if (k > 0) s += chip(x, y + (y > 460 ? 128 : -128), cl(k), null, o.label, c, "#0B1530", 28);
    });
    return s + sparkles(lt, a.seed || 15, 5);
  },

  // a program card with counters, session dots and chips
  stats(lt, p, dur, a, ctx) {
    const k = pop(lt, 0, .55);
    let s = DEFS + glow(450, 400, 300, TEAL, .16);
    s += `<g transform="translate(450 420) scale(${k.toFixed(3)}) translate(-450 -420)">
      <rect x="90" y="110" width="720" height="580" rx="50" fill="#0E1E46" stroke="${TEAL}" stroke-width="5"/>
      <path d="M140 110 H760 A50 50 0 0 1 810 160 V250 H90 V160 A50 50 0 0 1 140 110 Z" fill="${TEAL}" fill-opacity=".13"/>
      ${ic(a.icon || "rocket", 735, 180, 70, AMBER, 2)}${txt(430, 200, a.title, 50, INK, 700)}
      ${a.sub ? txt(450, 315, a.sub, 34, MUTED, 600) : ""}`;
    let qMax = 0;
    (a.nums || []).forEach((o, i) => {
      const x = i === 0 ? 620 : 280, c0 = ctx.wt(o.at) - .1, q = ez(at(lt, c0, .9)), kk = pop(lt, c0 - .1);
      if (i === 0) qMax = q;
      if (kk > 0) s += `<g transform="translate(${x} 450) scale(${kk.toFixed(3)})"><text x="0" y="55" font-family="Grotesk" font-weight="700" font-size="170" fill="${i ? AMBER : TEAL}" text-anchor="middle">${Math.round(o.v * q)}</text>${txt(0, 135, o.label, 44, INK, 700)}</g>`;
    });
    const nd = a.dots || 15;
    for (let i = 0; i < nd; i++) {
      const x = 740 - i * (580 / (nd - 1)), on = i < Math.round(nd * qMax);
      s += `<circle cx="${x.toFixed(1)}" cy="640" r="11" fill="${on ? TEAL : "#22356E"}"/>`;
    }
    s += `</g>`;
    if (a.chips) s += chipRow(800, a.chips, lt, ctx, 32);
    return s + sparkles(lt, 17, 5);
  },

  // the plant story: 0 wilting, 1 the idea, 2 the sensor-and-pump system waters it
  plant(lt, p, dur, a, ctx) {
    const st = a.stage || 0;
    let d = st === 0 ? .2 + .8 * ez(cl(p * 1.15)) : 1;
    const water = st === 2 ? at(lt, cueOr(ctx, a.waterAt, 1e9) - .1, 1.5) : 0;
    if (st === 2) d = 1 - ez(water);
    const g = 1 - d, stem = lerpCol("#9C8F52", "#3FBF7A", g), leaf = lerpCol("#B8A04A", "#59D98E", g);
    let s = DEFS + glow(450, 560, 260, st === 2 && water > 0 ? GREEN : AMBER, .12 + .1 * g);
    if (st < 2 || water <= 0) {
      const ks = at(lt, 0, .6);
      s += `<g opacity="${(ks * (st === 2 ? 1 - water : 1)).toFixed(2)}">${glow(170, 170, 120, AMBER, .35)}${rays(170, 170, 70, AMBER, lt, 1, 10)}${ic("sun", 170, 170, 96, AMBER, 2)}</g>`;
    }
    // pot and soil
    s += `<path d="M335 700 L565 700 L540 835 L360 835 Z" fill="#1B2B5C" stroke="${SKY}" stroke-width="4"/>
      <rect x="318" y="676" width="264" height="36" rx="12" fill="#22356E" stroke="${SKY}" stroke-width="4"/>
      <ellipse cx="450" cy="684" rx="118" ry="12" fill="${lerpCol("#7A5A34", "#4A3420", g)}"/>`;
    if (g < .5) s += `<path d="M410 684 l12 -6 l8 7 M470 686 l-10 -5 l-6 6" stroke="#3B2A18" stroke-width="3" fill="none" opacity="${(1 - 2 * g).toFixed(2)}"/>`;
    // stem: a quadratic curve that bends over as it wilts
    const P0 = [450, 684], C = [450 - 14 * d, 520 - 10 * d], P1 = [450 + 160 * d, 330 + 200 * d];
    const B = t => [(1 - t) ** 2 * P0[0] + 2 * (1 - t) * t * C[0] + t * t * P1[0], (1 - t) ** 2 * P0[1] + 2 * (1 - t) * t * C[1] + t * t * P1[1]];
    const T = t => Math.atan2(2 * (1 - t) * (C[1] - P0[1]) + 2 * t * (P1[1] - C[1]), 2 * (1 - t) * (C[0] - P0[0]) + 2 * t * (P1[0] - C[0])) * 180 / Math.PI;
    s += `<path d="M${P0} Q${C} ${P1}" fill="none" stroke="${stem}" stroke-width="13" stroke-linecap="round"/>`;
    [[.3, 1], [.48, -1], [.66, 1], [.82, -1]].forEach(([t, side], i) => {
      const [x, y] = B(t), ang = T(t) + side * (62 - 20 * g) + 70 * d * (side > 0 ? 1 : -.2), sc = .9 + .25 * g - i * .06;
      s += `<path d="M0 0 Q36 -26 82 0 Q36 26 0 0Z" transform="translate(${x.toFixed(1)} ${y.toFixed(1)}) rotate(${ang.toFixed(1)}) scale(${sc.toFixed(2)})" fill="${leaf}" stroke="${stem}" stroke-width="2"/>`;
    });
    const [fx, fy] = B(1), fr = 26 + 10 * g;
    for (let i = 0; i < 6; i++) { const q = i * Math.PI / 3 + lt * .3; s += `<circle cx="${(fx + fr * .8 * Math.cos(q)).toFixed(1)}" cy="${(fy + fr * .8 * Math.sin(q)).toFixed(1)}" r="${(fr * .62).toFixed(1)}" fill="${lerpCol("#C9A86A", "#FFB547", g)}" opacity=".9"/>`; }
    s += `<circle cx="${fx.toFixed(1)}" cy="${fy.toFixed(1)}" r="${(fr * .55).toFixed(1)}" fill="${lerpCol("#8A6A3A", "#FF8A5B", g)}"/>`;
    if (st === 0) s += chip(185, 690, pop(lt, cueOr(ctx, a.dryAt, 1.2) - .1), "droplet", a.dryLabel || "تربة جافّة", RED, "#fff", 30);
    if (st === 1) {
      const kq = pop(lt, cueOr(ctx, a.askAt, .8) - .1), ki = pop(lt, cueOr(ctx, a.ideaAt, 2) - .1);
      s += badge(170, 560, 78, "user", TEAL, pop(lt, 0), "", INK);
      if (kq > 0) {
        [[245, 455, 14], [290, 395, 20], [345, 330, 26]].forEach(([x, y, r], i) => s += `<circle cx="${x}" cy="${y}" r="${r * cl(kq * 2 - i * .3)}" fill="#0E1E46" stroke="${MINT}" stroke-width="3"/>`);
        s += `<g transform="translate(600 210) scale(${kq.toFixed(3)})"><ellipse rx="225" ry="135" fill="#0E1E46" stroke="${MINT}" stroke-width="4"/>
          ${ic("lightbulb", -110, -5, 96, AMBER, 2)}${glow(-110, -5, 60, AMBER, .3 * (.6 + .4 * Math.sin(lt * 4)))}
          ${ki > 0 ? `<g transform="translate(70 0) scale(${ki.toFixed(3)})">${ic("droplet", -30, 0, 90, SKY, 2)}<text x="52" y="30" font-family="Readex" font-weight="700" font-size="90" fill="${AMBER}" text-anchor="middle">؟</text></g>` : ""}</g>`;
      }
    }
    if (st === 2) {
      const kS = pop(lt, cueOr(ctx, a.sensorAt, .4) - .1), kC = pop(lt, cueOr(ctx, a.chipAt, 1.2) - .1), kP = pop(lt, cueOr(ctx, a.pumpAt, 2) - .1);
      if (kS > 0) {   // moisture sensor in the soil, wired to the board
        s += `<g opacity="${cl(kS).toFixed(2)}"><rect x="392" y="600" width="18" height="110" rx="6" fill="${MUTED}"/><rect x="372" y="570" width="58" height="42" rx="10" fill="#0E1E46" stroke="${TEAL}" stroke-width="3"/>
          <text x="401" y="600" font-family="Grotesk" font-weight="700" font-size="24" fill="${TEAL}" text-anchor="middle">${Math.round(18 + 52 * g)}%</text></g>`;
        if (kC > 0) s += `<path d="M430 590 C520 560 600 560 660 590" fill="none" stroke="${TEAL}" stroke-width="4" stroke-dasharray="8 8"/>` + flowDots(430, 590, 660, 590, lt, 3, MINT, .8, 6, cl(kC));
      }
      if (kC > 0) {   // the board, with code on it
        s += `<g transform="translate(735 600) scale(${kC.toFixed(3)})"><rect x="-90" y="-80" width="180" height="160" rx="22" fill="#0E1E46" stroke="${TEAL}" stroke-width="4"/>${ic("cpu", 0, -18, 80, TEAL, 2)}`;
        for (let i = 0; i < 3; i++) { const w = 40 + 40 * ((Math.sin(lt * 6 + i * 2) + 1) / 2); s += `<rect x="${55 - w}" y="${36 + i * 13}" width="${w.toFixed(1)}" height="7" rx="3" fill="${[AMBER, MINT, SKY][i]}"/>`; }
        s += `</g>`;
      }
      if (kP > 0) {   // pump and hose over the pot
        s += `<path d="M735 680 C735 880 190 880 190 690" fill="none" stroke="${TEAL}" stroke-width="4" stroke-dasharray="8 8" opacity="${cl(kP).toFixed(2)}"/>` + flowDots(735, 860, 190, 860, lt, 3, MINT, .5, 5, cl(kP) * .6);
        s += `<g transform="translate(190 610) scale(${kP.toFixed(3)})"><rect x="-75" y="-75" width="150" height="150" rx="24" fill="#0E1E46" stroke="${SKY}" stroke-width="4"/>${ic("droplet", 0, 0, 80, SKY, 2)}</g>`;
        s += `<path d="M190 535 C190 430 330 430 360 540" fill="none" stroke="${SKY}" stroke-width="10" stroke-linecap="round" opacity="${cl(kP).toFixed(2)}"/>`;
      }
      if (water > 0 && water < 1) for (let i = 0; i < 7; i++) {
        const f = (lt * 1.6 + i / 7) % 1, y = 548 + f * 130;
        s += `<path d="M0 -10 Q8 2 0 10 Q-8 2 0 -10Z" transform="translate(${362 + (i % 3) * 6} ${y.toFixed(1)}) scale(1.2)" fill="${SKY}" opacity="${(Math.sin(f * Math.PI) * (1 - water * .5)).toFixed(2)}"/>`;
      }
      if (water >= .6) s += sparkles(lt, 31, 8);
    }
    return s;
  },

  // a turning globe with pins; zoom, chips under it
  globe(lt, p, dur, a, ctx) {
    const z = a.zoom || 1, cx = 450, cy = a.cy || 400, R = 250 * z, k = pop(lt, 0, .6);
    let s = DEFS + glow(cx, cy, R + 40, SKY, .2) + `<defs><clipPath id="gl"><circle cx="0" cy="0" r="${R}"/></clipPath></defs>`;
    s += `<g transform="translate(${cx} ${cy}) scale(${k.toFixed(3)})"><circle r="${R}" fill="#0E1E46" stroke="${SKY}" stroke-width="4"/><g clip-path="url(#gl)">`;
    const sh = ((lt * 14) % 400) - 200;
    [[-120, -60, 150, 70, -20], [60, 10, 120, 90, 15], [170, 120, 90, 60, -10], [-60, 120, 110, 50, 25], [230, -90, 100, 60, 10]].forEach(([x, y, rx, ry, rot]) =>
      s += `<ellipse cx="${(x + sh) * z}" cy="${y * z}" rx="${rx * z}" ry="${ry * z}" transform="rotate(${rot} ${(x + sh) * z} ${y * z})" fill="${TEAL}" opacity=".16"/>`);
    [-.6, -.3, 0, .3, .6].forEach(f => { const rx = Math.sqrt(1 - f * f) * R; s += `<ellipse cx="0" cy="${f * R}" rx="${rx.toFixed(1)}" ry="${(rx * .1).toFixed(1)}" fill="none" stroke="${SKY}" stroke-opacity=".25" stroke-width="2"/>`; });
    for (let i = 0; i < 6; i++) { const ph = (lt * .12 + i / 6) % 1, rx = Math.abs(Math.cos(ph * Math.PI)) * R; s += `<ellipse cx="0" cy="0" rx="${rx.toFixed(1)}" ry="${R}" fill="none" stroke="${SKY}" stroke-opacity=".2" stroke-width="2"/>`; }
    s += `</g></g>`;
    (a.pins || []).forEach((o, i) => {
      const x = cx + o.x * z, y = cy + o.y * z, kk = pop(lt, cueOr(ctx, o.at, .5 + i * .3) - .1), c = o.col || TEAL;
      if (kk <= 0) return;
      const pu = (lt * .8 + i * .2) % 1;
      s += `<circle cx="${x}" cy="${y}" r="${(16 + 50 * pu).toFixed(1)}" fill="none" stroke="${c}" stroke-width="3" opacity="${(1 - pu).toFixed(2)}"/>`;
      s += `<g transform="translate(${x} ${y}) scale(${kk.toFixed(3)})"><path d="M0 0 C-30 -38 -34 -58 -34 -70 A34 34 0 1 1 34 -70 C34 -58 30 -38 0 0Z" fill="${c}"/>${ic(o.icon || "school", 0, -70, 36, "#0B1530", 2.4)}</g>`;
      if (o.label) s += chip(x, y - 140, kk, null, o.label, c, "#0B1530", 30);
    });
    if (a.chips) s += chipRow(a.chipY || 820, a.chips, lt, ctx, 30, 18);
    return s + sparkles(lt, a.seed || 19, 6);
  },

  // rising lines: one starts early and leads; optional bracket for the lead
  chart(lt, p, dur, a, ctx) {
    const X0 = 140, X1 = 760, Y0 = 690, Y1 = 220;
    let s = DEFS + glow(560, 400, 260, TEAL, .14);
    const kA = at(lt, 0, .5);
    s += `<g opacity="${kA.toFixed(2)}"><line x1="${X0}" y1="${Y0}" x2="${X1 + 40}" y2="${Y0}" stroke="${MUTED}" stroke-width="4" stroke-linecap="round"/>
      <line x1="${X0}" y1="${Y0}" x2="${X0}" y2="${Y1 - 50}" stroke="${MUTED}" stroke-width="4" stroke-linecap="round"/>`;
    for (let i = 1; i <= 4; i++) s += `<line x1="${X0}" x2="${X1 + 40}" y1="${Y0 - i * 110}" y2="${Y0 - i * 110}" stroke="${MUTED}" stroke-opacity=".12" stroke-width="2"/>`;
    s += `</g>`;
    const ends = [];
    (a.lines || []).forEach((L, i) => {
      const t0 = cueOr(ctx, L.at, .3 + i * .5), q = ez(at(lt, t0, L.draw || 1.8)), c = L.col || (i ? MUTED : TEAL);
      const xs = X0 + (X1 - X0) * (L.start || 0), yE = Y0 - (Y0 - Y1) * (L.h || 1);
      const pts = []; for (let j = 0; j <= 40; j++) { const t = q * j / 40; pts.push([xs + (X1 - xs) * t, Y0 - (Y0 - yE) * Math.pow(t, 1.5)]); }
      if (q > 0) {
        s += `<polyline points="${pts.map(v => v.map(u => u.toFixed(1)).join(",")).join(" ")}" fill="none" stroke="${c}" stroke-width="${i ? 7 : 10}" stroke-linecap="round" stroke-linejoin="round"/>`;
        const hd = pts[pts.length - 1];
        s += `<g transform="translate(${hd[0].toFixed(1)} ${hd[1].toFixed(1)})"><circle r="${i ? 30 : 40}" fill="#0E1E46" stroke="${c}" stroke-width="4"/>${ic(L.icon || "user", 0, 0, i ? 34 : 46, c, 2.2)}</g>`;
        if (L.label) s += chip(xs + 10, Y0 + 62, pop(lt, t0), null, L.label, c, "#0B1530", 28);
      }
      ends.push([X1, yE, q]);
    });
    if (a.gap && ends.length > 1 && ends[1][2] > .98) {
      const kg = pop(lt, ctx.wt(a.gap.at) - .1), y1 = ends[0][1], y2 = ends[1][1], xb = X1 + 70;
      if (kg > 0) s += `<g opacity="${cl(kg).toFixed(2)}"><path d="M${xb - 16} ${y1} H${xb} V${y2} H${xb - 16}" fill="none" stroke="${AMBER}" stroke-width="5" stroke-linecap="round"/></g>` + chip(500, 120, kg, "trending", a.gap.t, AMBER);
    }
    if (a.top) s += chip(500, 120, pop(lt, ctx.wt(a.top.at) - .1), a.top.icon || "star", a.top.t, AMBER);
    return s + sparkles(lt, a.seed || 27, 5);
  },

  // a centre figure with question bubbles rising out of it
  bubbles(lt, p, dur, a, ctx) {
    const cx = 450, cy = a.cy || 620, k = pop(lt, 0, .55), c0 = a.col || TEAL, icons = a.icons || ["q"], n = a.n || 12;
    let s = DEFS + glow(cx, cy, 230, c0, .2);
    for (let i = 0; i < n; i++) {
      const life = 3.4, ph = ((lt + i * life / n) % life) / life, ap = at(lt, .25 + i * .12, .4);
      const lane = ((i * 7) % n) / (n - 1) - .5, x = cx + lane * (150 + 520 * ph) + Math.sin(lt * 1.3 + i * 1.7) * 18, y = cy - 150 - ph * 480;
      const r = 30 + (i % 3) * 9, op = Math.sin(ph * Math.PI) * ap, nm = icons[i % icons.length], col = [AMBER, TEAL, SKY, MINT][i % 4];
      if (op <= .01) continue;
      s += `<g opacity="${op.toFixed(2)}" transform="translate(${x.toFixed(1)} ${y.toFixed(1)})"><circle r="${r}" fill="#0E1E46" stroke="${col}" stroke-width="3"/>` +
        (nm === "q" ? `<text x="0" y="${(r * .42).toFixed(1)}" font-family="Readex" font-weight="700" font-size="${(r * 1.25).toFixed(0)}" fill="${col}" text-anchor="middle">؟</text>` : ic(nm, 0, 0, r * 1.1, col, 2)) + `</g>`;
    }
    s += badge(cx, cy, a.r || 125, a.center || "smile", c0, k, "", INK);
    if (a.chip) s += chip(cx, cy + 200, pop(lt, cueOr(ctx, a.chip.at, .8) - .1), a.chip.icon || null, a.chip.t, a.chip.col || AMBER);
    return s + sparkles(lt, a.seed || 23, 5);
  },

  // a sprout grows; its branches carry badges that pop on cue
  grow(lt, p, dur, a, ctx) {
    const h = ez(at(lt, .05, Math.min(2.2, dur * .55)));
    let s = DEFS + glow(450, 560, 260, GREEN, .14);
    s += `<ellipse cx="450" cy="790" rx="230" ry="34" fill="#3B2A18"/><ellipse cx="450" cy="782" rx="200" ry="22" fill="#5A4026"/>`;
    const topY = 790 - 470 * h;
    s += `<path d="M450 790 C430 ${790 - 160 * h} 470 ${790 - 320 * h} 450 ${topY}" fill="none" stroke="#3FBF7A" stroke-width="16" stroke-linecap="round"/>`;
    const br = ez(at(lt, .9, 1));
    if (br > 0) {
      s += `<path d="M446 620 Q380 600 ${446 - 150 * br} ${620 - 110 * br}" fill="none" stroke="#3FBF7A" stroke-width="11" stroke-linecap="round"/>`;
      s += `<path d="M452 560 Q520 540 ${452 + 150 * br} ${560 - 110 * br}" fill="none" stroke="#3FBF7A" stroke-width="11" stroke-linecap="round"/>`;
      [[400, 610, -150], [500, 552, -30], [430, 700, -160], [470, 660, -20]].forEach(([x, y, r]) =>
        s += `<path d="M0 0 Q30 -22 70 0 Q30 22 0 0Z" transform="translate(${x} ${y}) rotate(${r}) scale(${br.toFixed(2)})" fill="#59D98E"/>`);
    }
    const it = a.items || [];
    const P = [[602, 450], [296, 510]];
    it.forEach((o, i) => s += badge(P[i][0], P[i][1], 74, o.icon, o.col || [TEAL, SKY][i], pop(lt, cueOr(ctx, o.at, 1.5 + i * .6) - .15), o.label || "", INK));
    if (a.top) { const kt = pop(lt, cueOr(ctx, a.top.at, 1.2) - .1); if (kt > 0) s += rays(450, topY - 70, 80, AMBER, lt, kt, 10) + badge(450, topY - 70, 70, a.top.icon || "lightbulb", AMBER, kt, "", INK); }
    return s + sparkles(lt, a.seed || 29, 6);
  },

  // a big icon with rays and confetti
  burst(lt, p, dur, a, ctx) {
    const k = pop(lt, 0, .6), c0 = a.col || AMBER;
    let s = DEFS + glow(450, 420, 300, c0, .26) + rays(450, 420, 200, c0, lt, k, 16);
    s += `<g transform="translate(450 420) scale(${(k * (1 + .03 * Math.sin(lt * 3))).toFixed(3)})"><circle r="175" fill="#0E1E46" stroke="${c0}" stroke-width="6"/><circle r="155" fill="none" stroke="${c0}" stroke-opacity=".35" stroke-width="2"/>${ic(a.icon || "award", 0, 0, 190, c0, 1.6)}</g>`;
    s += confetti(lt, 3, 18, at(lt, .3, .6));
    if (a.label) s += chip(450, 735, pop(lt, cueOr(ctx, a.labelAt, .5) - .1), a.labelIcon || null, a.label, c0);
    return s;
  },

  // blocks drop into a pyramid with an idea on top; memorising gets a cross
  stack(lt, p, dur, a, ctx) {
    const B = [[290, 700], [450, 700], [610, 700], [370, 585], [530, 585], [450, 470]];
    const I = a.icons || ["flask", "blocks", "code", "wrench", "cpu", "lightbulb"];
    const t0 = cueOr(ctx, a.at, .2), step = Math.max(.18, Math.min(.35, (dur - 1.2) / 8));
    let s = DEFS + glow(450, 560, 280, TEAL, .14);
    B.forEach(([x, y], i) => {
      const q = at(lt, t0 + i * step, .45); if (q <= 0) return;
      const yy = y - 260 * (1 - back(q)), c = [TEAL, AMBER, SKY, AMBER, TEAL, GREEN][i];
      s += `<g transform="translate(${x} ${yy.toFixed(1)})" opacity="${cl(q * 2).toFixed(2)}"><rect x="-74" y="-52" width="148" height="104" rx="18" fill="#0E1E46" stroke="${c}" stroke-width="5"/>${ic(I[i], 0, 0, 56, c, 2)}</g>`;
    });
    const top = at(lt, t0 + 6 * step + .2, .6);
    if (top > 0) s += rays(450, 470, 95, GREEN, lt, top, 12);
    if (a.no) { const kn = pop(lt, ctx.wt(a.no.at) - .1); s += badge(170, 230, 72, "bookx", RED, kn, "", INK); if (kn > 0) s += chip(170, 345, kn, null, a.no.t, RED, "#fff", 28); }
    if (a.chips) s += chipRow(860, a.chips, lt, ctx, 30, 18);
    return s + sparkles(lt, a.seed || 33, 5);
  },

  // a grid of students: one «genius» in a spotlight, or everyone discovering a talent
  team(lt, p, dur, a, ctx) {
    const xs = [180, 360, 540, 720], ys = [200, 400, 600], mode = a.mode || "all", g = a.g ?? 5;
    const icons = a.icons || ["wrench", "code", "palette", "bot", "lightbulb", "puzzle", "cpu", "star", "heart", "rocket", "chart", "sparkles"];
    const cols = [TEAL, AMBER, SKY, GREEN];
    let s = DEFS + glow(450, 400, 260, mode === "genius" ? AMBER : TEAL, .14);
    const lk = a.linkAt != null ? at(lt, ctx.wt(a.linkAt) - .1, .6) : 0, rv = a.allAt != null ? ctx.wt(a.allAt) : 1e9;
    if (lk > 0) {
      ys.forEach(y => xs.forEach((x, j) => { if (j < 3) s += `<line x1="${x + 70}" y1="${y}" x2="${xs[j + 1] - 70}" y2="${y}" stroke="${MINT}" stroke-width="4" opacity="${(.5 * lk).toFixed(2)}"/>`; }));
      xs.forEach(x => ys.forEach((y, j) => { if (j < 2) s += `<line x1="${x}" y1="${y + 70}" x2="${x}" y2="${ys[j + 1] - 70}" stroke="${MINT}" stroke-width="4" opacity="${(.5 * lk).toFixed(2)}"/>`; }));
    }
    if (mode === "genius") {
      const [gx, gy] = [xs[g % 4], ys[Math.floor(g / 4)]], ks = at(lt, .2, .6);
      s += `<path d="M${gx - 40} -20 L${gx + 40} -20 L${gx + 150} ${gy + 90} L${gx - 150} ${gy + 90} Z" fill="${AMBER}" opacity="${(.12 * ks).toFixed(2)}"/>`;
    }
    let i = 0;
    ys.forEach(y => xs.forEach(x => {
      const k = pop(lt, .05 + i * .04);
      let col = "#2A3A66", icon = "user", sx = 1, sc = .8;
      if (mode === "genius" && i === g) { col = AMBER; icon = "crown"; sc = 1; }
      if (mode === "all") {
        const f = at(lt, rv - .1 + i * .07, .35);
        if (f > 0) { sx = Math.abs(Math.cos(Math.PI * f)); if (f >= .5) { icon = icons[i % icons.length]; col = cols[i % 4]; sc = 1; } }
      }
      if (k > 0) s += `<g transform="translate(${x} ${y}) scale(${(k * sc * sx).toFixed(3)} ${(k * sc).toFixed(3)})"><circle r="68" fill="#0E1E46" stroke="${col}" stroke-width="4"/>${ic(icon, 0, 0, 70, col === "#2A3A66" ? "#4A5A86" : col, 2)}</g>`;
      if (col !== "#2A3A66" && k > .5) s += glow(x, y, 70, col, .18);
      i++;
    }));
    if (a.chip) s += chip(450, 800, pop(lt, cueOr(ctx, a.chip.at, .8) - .1), a.chip.icon || null, a.chip.t, a.chip.col || AMBER);
    return s + sparkles(lt, a.seed || 7, 5);
  },

  // a small child alone with a huge machine
  alone(lt, p, dur, a, ctx) {
    const kB = pop(lt, 0, .7), kC = pop(lt, .3, .5), kQ = pop(lt, cueOr(ctx, a.at, .9) - .1);
    let s = DEFS;
    s += glow(590, 360, 240, SKY, .32 * kB);
    s += `<g transform="translate(590 360) scale(${kB.toFixed(3)})"><circle r="185" fill="#0E1E46" stroke="${SKY}" stroke-width="6"/><circle r="165" fill="none" stroke="${SKY}" stroke-opacity=".3" stroke-width="2"/>${ic("bot", 0, 0, 220, SKY, 1.6)}
      <circle cx="-38" cy="8" r="${(10 + 4 * Math.sin(lt * 5)).toFixed(1)}" fill="${MINT}" opacity=".8"/><circle cx="38" cy="8" r="${(10 + 4 * Math.sin(lt * 5)).toFixed(1)}" fill="${MINT}" opacity=".8"/></g>`;
    s += `<line x1="300" y1="600" x2="450" y2="480" stroke="${MUTED}" stroke-width="3" stroke-dasharray="6 10" opacity="${(.6 * kC).toFixed(2)}"/>`;
    s += badge(250, 650, 70, "user", TEAL, kC, "", INK);
    if (kQ > 0) s += `<g transform="translate(330 470) scale(${(kQ * (1 + .05 * Math.sin(lt * 5))).toFixed(3)})"><text x="0" y="60" font-family="Readex" font-weight="700" font-size="190" fill="${AMBER}" text-anchor="middle">؟</text></g>`;
    return s;
  },

  // the school and the Academy come together
  partner(lt, p, dur, a, ctx) {
    const c1 = cueOr(ctx, a.at, dur * .45), kS = pop(lt, 0, .55), j = ez(at(lt, c1 - .45, .8)), kL = pop(lt, c1 + .3, .5);
    const xS = 660, xA = -160 + 400 * j;
    let s = DEFS + glow(450, 430, 260, TEAL, .12 + .14 * j);
    if (kL > 0) s += `<line x1="${xA + 135}" y1="430" x2="${xS - 135}" y2="430" stroke="${MINT}" stroke-width="6" stroke-linecap="round" opacity="${cl(kL).toFixed(2)}"/>` + flowDots(xA + 135, 430, xS - 135, 430, lt, 4, AMBER, .8, 7, cl(kL));
    s += badge(xS, 430, 135, "school", TEAL, kS, "", INK);
    s += chip(xS, 640, kS, null, a.left || "المدرسة", TEAL, "#0B1530", 32);
    if (j > 0) {
      s += `<g transform="translate(${xA.toFixed(1)} 430)">${glow(0, 0, 150, TEAL, .25)}<rect x="-135" y="-135" width="270" height="270" rx="66" fill="#000C7C" stroke="${TEAL}" stroke-width="5"/><image href="../logo.png" x="-124" y="-124" width="248" height="248"/></g>`;
      s += chip(xA, 640, cl(j), null, a.right || "الأكاديمية", AMBER, "#0B1530", 32);
    }
    if (kL > 0) s += badge(450, 430, 58, "handshake", AMBER, kL, "", INK) + rays(450, 430, 78, AMBER, lt, kL, 10);
    return s + sparkles(lt, a.seed || 37, 6);
  },

  // will AI take the teacher's place?
  replace(lt, p, dur, a, ctx) {
    const kT = pop(lt, 0, .5), kB = pop(lt, .35, .5), kQ = pop(lt, cueOr(ctx, a.at, 1.2) - .1);
    const nud = 24 * Math.sin(lt * 2.4) * cl(kB);
    let s = DEFS + glow(660, 430, 200, AMBER, .2) + glow(240, 430, 200, SKY, .2);
    if (kB > 0) {
      const off = (-lt * 40) % 36;
      s += `<path d="M290 280 Q450 150 610 280" fill="none" stroke="${SKY}" stroke-width="5" stroke-dasharray="14 12" stroke-dashoffset="${off.toFixed(1)}" opacity="${cl(kB).toFixed(2)}"/><path d="M596 252 L614 284 L578 288" fill="none" stroke="${SKY}" stroke-width="5" stroke-linecap="round" stroke-linejoin="round" opacity="${cl(kB).toFixed(2)}"/>`;
      s += `<path d="M610 580 Q450 710 290 580" fill="none" stroke="${AMBER}" stroke-width="5" stroke-dasharray="14 12" stroke-dashoffset="${off.toFixed(1)}" opacity="${cl(kB).toFixed(2)}"/><path d="M304 608 L286 576 L322 572" fill="none" stroke="${AMBER}" stroke-width="5" stroke-linecap="round" stroke-linejoin="round" opacity="${cl(kB).toFixed(2)}"/>`;
    }
    s += badge(660, 430, 130, "teacher", AMBER, kT, "", INK) + chip(660, 640 + 30, kT, null, a.left || "المعلّم", AMBER, "#0B1530", 32);
    s += badge(240 + nud, 430, 130, "bot", SKY, kB, "", INK) + chip(240, 640 + 30, kB, null, a.right || "الذكاء الاصطناعي", SKY, "#0B1530", 30);
    if (kQ > 0) s += `<g transform="translate(450 430) scale(${(kQ * (1 + .05 * Math.sin(lt * 5))).toFixed(3)})"><circle r="62" fill="${AMBER}"/><text x="0" y="36" font-family="Readex" font-weight="700" font-size="100" fill="#0B1530" text-anchor="middle">؟</text></g>`;
    return s + sparkles(lt, a.seed || 39, 5);
  },

  // a chain of steps from right to left, with an optional side note above it
  flow(lt, p, dur, a, ctx) {
    const N = a.nodes, n = N.length, y = a.y || 560, xs = n === 2 ? [650, 250] : n === 3 ? [720, 450, 180] : [760, 553, 347, 140];
    let s = DEFS + glow(450, y, 280, TEAL, .14);
    if (a.side) {
      const o = a.side, ks = pop(lt, cueOr(ctx, o.at, .2) - .15), dim = a.sideDim != null ? at(lt, ctx.wt(a.sideDim), .5) : 0;
      if (ks > 0) s += `<g opacity="${(1 - .6 * dim).toFixed(2)}">${badge(450, 200, 78, o.icon, o.col || MUTED, ks, "", INK)}${chip(450, 318, ks, null, o.label, o.col || MUTED, "#0B1530", 28)}</g>`;
    }
    N.forEach((o, i) => {
      const t0 = cueOr(ctx, o.at, .4 + i * .6), k = pop(lt, t0 - .15), c = o.col || [RED, AMBER, GREEN, TEAL][i % 4];
      if (i > 0) {
        const d = at(lt, t0 - .45, .4), x1 = xs[i - 1] - 95, x2 = xs[i] + 95;
        if (d > 0) s += `<line x1="${x1}" y1="${y}" x2="${(x1 + (x2 - x1) * d).toFixed(1)}" y2="${y}" stroke="${c}" stroke-width="5" stroke-linecap="round" stroke-dasharray="10 10"/>` + flowDots(x1, y, x2, y, lt, 3, c, .8, 6, d) +
          (d >= 1 ? `<path d="M${x2 + 18} ${y - 14} L${x2} ${y} L${x2 + 18} ${y + 14}" fill="none" stroke="${c}" stroke-width="5" stroke-linecap="round"/>` : "");
      }
      s += badge(xs[i], y, 88, o.icon, c, k, "", INK);
      if (k > 0) s += chip(xs[i], y + 150, cl(k), null, o.label, c, "#0B1530", 28);
    });
    if (a.done) { const kd = at(lt, ctx.wt(a.done) + .1, .6); if (kd > 0) s += rays(xs[n - 1], y, 115, N[n - 1].col || GREEN, lt, kd, 12); }
    return s + sparkles(lt, a.seed || 41, 5);
  },

};
