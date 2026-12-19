// Animated kid-friendly illustrations for the "from zero to hero" episodes (first_template.html).
// Each scene draws into a 876x736 SVG for a time t (seconds since the card appeared) and a stage:
// "build" (one part highlighted, nothing running yet) or "hero" (the finished project, running).
(function () {
  const TAU = Math.PI * 2;
  const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
  const eo = x => 1 - Math.pow(1 - clamp(x), 3);
  const mix = (a, b, k) => { const pa = a.match(/\w\w/g).map(h => parseInt(h, 16)), pb = b.match(/\w\w/g).map(h => parseInt(h, 16));
    return '#' + pa.map((v, i) => Math.round(v + (pb[i] - v) * k).toString(16).padStart(2, '0')).join(''); };
  const F = 'font-family="Readex" font-weight="700"';

  function lab(x, y, txt, col, a = 1, size = 34) {
    if (a <= 0.01) return '';
    return `<foreignObject x="${x - 260}" y="${y - 32}" width="520" height="64" opacity="${a.toFixed(3)}"><div xmlns="http://www.w3.org/1999/xhtml" class="lab" style="--c:${col};font-size:${size}px"><span>${txt}</span></div></foreignObject>`;
  }
  function pulse(x, y, r, t, col) {
    let s = '';
    for (let k = 0; k < 2; k++) { const p = (t * 0.9 + k * 0.5) % 1;
      s += `<circle cx="${x}" cy="${y}" r="${(r + p * 44).toFixed(1)}" fill="none" stroke="${col}" stroke-width="${(7 * (1 - p)).toFixed(1)}" opacity="${(1 - p).toFixed(2)}"/>`; }
    return s;
  }
  function board(x, y, t, on) {
    let s = `<rect x="${x - 62}" y="${y - 40}" width="124" height="80" rx="14" fill="#1f2a48" stroke="#0e1530" stroke-width="4"/>`;
    for (let i = 0; i < 6; i++) s += `<rect x="${x - 50 + i * 19}" y="${y - 49}" width="8" height="10" fill="#c9d3e8"/><rect x="${x - 50 + i * 19}" y="${y + 39}" width="8" height="10" fill="#c9d3e8"/>`;
    s += `<rect x="${x - 28}" y="${y - 16}" width="56" height="32" rx="6" fill="#2c3b66"/>`;
    const blink = on && Math.floor(t * 3) % 2 === 0;
    s += `<circle cx="${x + 40}" cy="${y - 22}" r="7" fill="${blink ? '#2EE6C5' : '#3b4a6b'}"/>`;
    return s;
  }
  function sun(x, y, t, r = 52) {
    let s = '';
    for (let i = 0; i < 12; i++) { const a = i / 12 * TAU + t * 0.6;
      s += `<line x1="${(x + Math.cos(a) * (r + 12)).toFixed(1)}" y1="${(y + Math.sin(a) * (r + 12)).toFixed(1)}" x2="${(x + Math.cos(a) * (r + 32)).toFixed(1)}" y2="${(y + Math.sin(a) * (r + 32)).toFixed(1)}" stroke="#FFC93C" stroke-width="8" stroke-linecap="round"/>`; }
    s += `<circle cx="${x}" cy="${y}" r="${r}" fill="#FFD54A"/><circle cx="${x - 15}" cy="${y - 8}" r="6" fill="#7a4b00"/><circle cx="${x + 15}" cy="${y - 8}" r="6" fill="#7a4b00"/>`;
    s += `<path d="M${x - 17},${y + 13} Q${x},${y + 28} ${x + 17},${y + 13}" stroke="#7a4b00" stroke-width="5" fill="none" stroke-linecap="round"/>`;
    return s;
  }
  function cloud(x, y, k = 1, col = '#ffffff') {
    return `<g transform="translate(${x.toFixed(1)} ${y}) scale(${k})" fill="${col}"><circle cx="0" cy="0" r="34"/><circle cx="38" cy="-14" r="40"/><circle cx="80" cy="0" r="32"/><rect x="0" y="0" width="80" height="32"/></g>`;
  }
  function sky(id, top, bot) {
    return `<defs><linearGradient id="${id}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="${top}"/><stop offset="1" stop-color="${bot}"/></linearGradient></defs><rect width="876" height="736" fill="url(#${id})"/>`;
  }
  function hills(c1 = '#9bdc7f', c2 = '#74c463') {
    return `<path d="M0,400 C160,330 320,350 470,395 C620,440 760,360 876,385 L876,736 L0,736Z" fill="${c1}"/>` +
           `<path d="M0,450 C210,410 390,430 540,452 C690,474 790,440 876,448 L876,736 L0,736Z" fill="${c2}"/>`;
  }
  function plant(x, y, g, t, i) {
    const h = 150 * g, sw = 4 * Math.sin(t * 1.6 + i), tx = x + sw * 1.5, ty = y - h;
    let s = `<path d="M${x},${y} Q${(x + sw).toFixed(1)},${(y - h / 2).toFixed(1)} ${tx.toFixed(1)},${ty.toFixed(1)}" stroke="#2f9e44" stroke-width="10" fill="none" stroke-linecap="round"/>`;
    [[0.45, -1], [0.7, 1], [0.92, -1]].forEach(([f, d]) => { const lx = x + sw * f, ly = y - h * f;
      s += `<ellipse cx="${(lx + d * 26 * g).toFixed(1)}" cy="${ly.toFixed(1)}" rx="${(30 * g).toFixed(1)}" ry="${(13 * g).toFixed(1)}" fill="#37b24d" transform="rotate(${d * -28} ${lx.toFixed(1)} ${ly.toFixed(1)})"/>`; });
    if (g > 0.85) s += `<circle cx="${tx.toFixed(1)}" cy="${(ty - 6).toFixed(1)}" r="${(16 * (g - 0.85) / 0.15).toFixed(1)}" fill="#ff5b5b"/>`;
    return s;
  }
  function car(x, y, col, t, moving, k = 1) {
    const wr = (moving ? t * 400 : 0) % 360;
    let s = `<g transform="translate(${x.toFixed(1)} ${y}) scale(${k})">`;
    s += `<rect x="-70" y="-46" width="140" height="44" rx="16" fill="${col}"/><path d="M-40,-46 L-24,-78 L30,-78 L46,-46Z" fill="${col}"/>`;
    s += `<path d="M-30,-48 L-18,-72 L0,-72 L0,-48Z" fill="#cfefff"/><path d="M6,-48 L6,-72 L26,-72 L38,-48Z" fill="#cfefff"/>`;
    [-40, 40].forEach(wx => { s += `<g transform="translate(${wx} 0) rotate(${wr})"><circle r="20" fill="#222"/><circle r="8" fill="#bbb"/><rect x="-2" y="-18" width="4" height="36" fill="#555"/></g>`; });
    s += `<circle cx="66" cy="-26" r="7" fill="#fff59d"/></g>`;
    return s;
  }

  const SC = {};

  // ------------------------------------------------------------------ smart farm
  SC.farm = (t, st) => {
    const hero = st === 'hero';
    let s = sky('skf', '#7cc8ff', '#dff3ff');
    s += cloud(150 + 20 * Math.sin(t * 0.5), 110, 1) + cloud(440 + 16 * Math.sin(t * 0.4 + 1), 70, 0.8);
    s += sun(745, 110, t) + hills();
    s += `<rect x="96" y="300" width="10" height="170" fill="#8a94a8"/><g transform="rotate(-18 100 300)"><rect x="36" y="262" width="132" height="78" rx="8" fill="#1c3f8a" stroke="#cfd8ee" stroke-width="5"/>` +
         [0, 1, 2].map(i => `<line x1="${36 + 44 * (i + 1)}" y1="262" x2="${36 + 44 * (i + 1)}" y2="340" stroke="#7aa3ff" stroke-width="2"/>`).join('') + `<line x1="36" y1="301" x2="168" y2="301" stroke="#7aa3ff" stroke-width="2"/></g>`;
    s += `<rect x="40" y="520" width="796" height="196" rx="28" fill="#8b5a2b"/>` + [0, 1, 2, 3].map(i => `<rect x="70" y="${548 + i * 40}" width="736" height="10" rx="5" fill="#6f4520"/>`).join('');
    s += `<rect x="150" y="498" width="450" height="14" rx="7" fill="#3fa9f5"/>`;
    s += `<path d="M688,532 C704,540 700,590 712,600" stroke="#0e1530" stroke-width="6" fill="none"/>` + board(772, 612, t, hero);
    const g = hero ? 0.55 + 0.45 * eo(t / 3.2) : 0.42;
    [220, 380, 540].forEach((x, i) => { s += plant(x, 600, g, t, i); });
    const water = hero && t > 0.5;
    [220, 380, 540].forEach(x => {
      s += `<rect x="${x - 7}" y="482" width="14" height="22" rx="4" fill="#2a7fc0"/>`;
      if (water) for (let k = 0; k < 6; k++) { const p = (t * 1.5 + k / 6) % 1, dx = (k - 2.5) * 10;
        s += `<circle cx="${(x + dx * p * 2).toFixed(1)}" cy="${(486 + p * 100).toFixed(1)}" r="7" fill="#4fb3ff" opacity="${(1 - p * 0.6).toFixed(2)}"/>`; }
    });
    const m = hero ? Math.round(22 + 40 * eo((t - 0.6) / 3)) : 22;
    s += `<rect x="640" y="548" width="10" height="70" fill="#c0c8d8"/><rect x="664" y="548" width="10" height="70" fill="#c0c8d8"/><rect x="626" y="506" width="62" height="48" rx="8" fill="#14a38b" stroke="#0b6b5a" stroke-width="4"/>`;
    s += `<rect x="586" y="396" width="150" height="80" rx="16" fill="#fff" stroke="#0b1530" stroke-width="4"/><rect x="600" y="446" width="122" height="16" rx="8" fill="#e3e8f2"/>` +
         `<rect x="600" y="446" width="${(122 * m / 100).toFixed(1)}" height="16" rx="8" fill="${m < 30 ? '#ff5b5b' : '#2EE6C5'}"/>` +
         `<text x="661" y="436" text-anchor="middle" ${F} font-size="34" fill="#0b1530">${m}٪</text>`;
    if (!hero) { s += pulse(657, 530, 44, t, '#FFB547'); s += lab(520, 360, 'مستشعر رطوبة التربة', '#FFB547'); }
    else { s += lab(661, 360, 'رطوبة التربة', '#2EE6C5'); s += lab(380, 380, 'ريّ تلقائي', '#3fa9f5', eo((t - 0.8) / 0.5)); s += lab(150, 225, 'طاقة شمسية', '#FFB547', eo((t - 1.3) / 0.5)); }
    return s;
  };

  // ------------------------------------------------------------------ smart house
  SC.house = (t, st) => {
    const hero = st === 'hero';
    const n = hero ? eo((t - 0.5) / 1.6) : 0;
    let s = sky('skh', mix('7cc8ff', '1b2350', n), mix('dff3ff', '4a3a8a', n));
    if (n > 0.4) for (let i = 0; i < 26; i++) { const x = (i * 137) % 876, y = 30 + (i * 71) % 260;
      s += `<circle cx="${x}" cy="${y}" r="${2 + (i % 3)}" fill="#fff" opacity="${((n - 0.4) / 0.6 * (0.5 + 0.5 * Math.sin(t * 3 + i))).toFixed(2)}"/>`; }
    s += sun(740, 110 + n * 330, t);
    if (n > 0.3) { const my = 170 - (n - 0.3) * 70;
      s += `<path d="M110,${(my - 44).toFixed(1)} a44,44 0 1 0 0,88 a24,44 0 1 1 0,-88Z" fill="#fff5c0" opacity="${((n - 0.3) / 0.7).toFixed(2)}"/>`; }
    s += hills(mix('9bdc7f', '3c6b4a', n), mix('74c463', '2f5a3c', n));
    const on = hero && n > 0.55;
    s += `<rect x="232" y="300" width="420" height="300" rx="10" fill="${mix('ffe2b8', 'c9b08e', n * 0.6)}"/>`;
    s += `<path d="M206,316 L442,150 L678,316Z" fill="#ef5d5d"/><rect x="560" y="182" width="40" height="70" fill="#c94848"/>`;
    s += `<rect x="404" y="470" width="76" height="130" rx="8" fill="#8d5a3b"/><circle cx="466" cy="540" r="6" fill="#ffd54a"/>`;
    [[268, 360], [518, 360]].forEach(([x, y]) => {
      if (on) s += `<rect x="${x - 18}" y="${y - 18}" width="136" height="126" rx="18" fill="#ffe27a" opacity="${(0.35 + 0.1 * Math.sin(t * 4)).toFixed(2)}"/>`;
      s += `<rect x="${x}" y="${y}" width="100" height="90" rx="8" fill="${on ? '#ffe27a' : '#bfe6ff'}" stroke="#fff" stroke-width="8"/><line x1="${x + 50}" y1="${y}" x2="${x + 50}" y2="${y + 90}" stroke="#fff" stroke-width="6"/><line x1="${x}" y1="${y + 45}" x2="${x + 100}" y2="${y + 45}" stroke="#fff" stroke-width="6"/>`;
    });
    s += `<rect x="742" y="380" width="10" height="220" fill="#5b6478"/><circle cx="747" cy="370" r="22" fill="${on ? '#fff1a8' : '#d9dde6'}"/>` + (on ? `<circle cx="747" cy="370" r="60" fill="#fff1a8" opacity="0.25"/>` : '');
    s += `<path d="M300,228 a26,26 0 0 1 52,0 Z" fill="#14a38b" stroke="#0b6b5a" stroke-width="4"/>`;
    s += board(130, 560, t, hero);
    if (!hero) { s += pulse(326, 218, 34, t, '#FFB547'); s += lab(326, 120, 'مستشعر الضوء', '#FFB547'); }
    else { s += lab(442, 660, 'الأضواء تعمل وحدها', '#FFB547', eo((t - 1.6) / 0.5)); s += lab(326, 120, 'مستشعر الضوء', '#2EE6C5', eo((t - 0.3) / 0.5)); }
    return s;
  };

  // ------------------------------------------------------------------ smart school
  SC.school = (t, st) => {
    const hero = st === 'hero';
    let s = sky('sks', '#7cc8ff', '#e8f6ff') + cloud(90 + 15 * Math.sin(t * 0.5), 90, 0.9) + cloud(620 + 12 * Math.sin(t * 0.4), 70, 0.7) + hills();
    s += `<rect x="438" y="70" width="8" height="120" fill="#7b8399"/>`;
    const wave = k => (8 * Math.sin(t * 5 + k)).toFixed(1);
    s += `<path d="M446,76 Q480,${70 + +wave(0)} 514,76 L514,118 Q480,${112 + +wave(1)} 446,118Z" fill="#2EE6C5"/>`;
    s += `<rect x="120" y="250" width="640" height="370" rx="14" fill="#ffd8a8"/><rect x="104" y="232" width="672" height="36" rx="10" fill="#c0503f"/>`;
    s += `<circle cx="440" cy="300" r="42" fill="#fff" stroke="#0b1530" stroke-width="6"/>`;
    const hA = t * 20, mA = t * 240;
    s += `<line x1="440" y1="300" x2="${(440 + 22 * Math.sin(hA * Math.PI / 180)).toFixed(1)}" y2="${(300 - 22 * Math.cos(hA * Math.PI / 180)).toFixed(1)}" stroke="#0b1530" stroke-width="6" stroke-linecap="round"/>`;
    s += `<line x1="440" y1="300" x2="${(440 + 32 * Math.sin(mA * Math.PI / 180)).toFixed(1)}" y2="${(300 - 32 * Math.cos(mA * Math.PI / 180)).toFixed(1)}" stroke="#ff5b5b" stroke-width="4" stroke-linecap="round"/>`;
    for (let r = 0; r < 2; r++) for (let c = 0; c < 4; c++) { if (r === 1 && (c === 1 || c === 2)) continue;
      s += `<rect x="${160 + c * 150}" y="${370 + r * 120}" width="110" height="80" rx="8" fill="${hero ? '#fff4b8' : '#bfe6ff'}" stroke="#fff" stroke-width="6"/>`; }
    s += `<rect x="395" y="500" width="90" height="120" rx="8" fill="#8d5a3b"/>`;
    const temp = hero ? Math.round(24 + 8 * eo(t / 1.5)) : 24, fanOn = hero && temp > 28;
    s += `<rect x="62" y="380" width="30" height="170" rx="15" fill="#fff" stroke="#0b1530" stroke-width="4"/><circle cx="77" cy="560" r="24" fill="#ff5b5b" stroke="#0b1530" stroke-width="4"/>` +
         `<rect x="70" y="${(540 - (temp - 18) * 10).toFixed(1)}" width="14" height="${((temp - 18) * 10 + 10).toFixed(1)}" fill="#ff5b5b"/>` +
         `<text x="77" y="365" text-anchor="middle" ${F} font-size="32" fill="#0b1530">${temp}°</text>`;
    const fx = 765, fy = 430, fa = fanOn ? t * 900 : 20;
    s += `<rect x="${fx - 6}" y="${fy}" width="12" height="150" fill="#7b8399"/><circle cx="${fx}" cy="${fy}" r="58" fill="#e8f4ff" stroke="#0b1530" stroke-width="4"/>`;
    for (let i = 0; i < 3; i++) s += `<ellipse cx="${fx}" cy="${fy - 26}" rx="14" ry="30" fill="#6EC8FF" transform="rotate(${fa + i * 120} ${fx} ${fy})"/>`;
    s += `<circle cx="${fx}" cy="${fy}" r="10" fill="#0b1530"/>`;
    if (fanOn) for (let k = 0; k < 3; k++) { const p = (t * 1.2 + k / 3) % 1;
      s += `<path d="M${fx - 70 - p * 90},${fy - 30 + k * 30} q-20,-10 -40,0" stroke="#6EC8FF" stroke-width="5" fill="none" opacity="${(1 - p).toFixed(2)}" stroke-linecap="round"/>`; }
    const ring = hero && t > 2.2 && t < 3.4, bx = 640, by = 300, bw = ring ? 10 * Math.sin(t * 40) : 0;
    s += `<g transform="rotate(${bw.toFixed(1)} ${bx} ${by - 30})"><path d="M${bx - 30},${by + 20} Q${bx - 30},${by - 40} ${bx},${by - 40} Q${bx + 30},${by - 40} ${bx + 30},${by + 20}Z" fill="#FFB547" stroke="#7a4b00" stroke-width="4"/><circle cx="${bx}" cy="${by + 26}" r="8" fill="#7a4b00"/></g>`;
    if (ring) for (let k = 0; k < 3; k++) s += `<path d="M${bx + 44 + k * 14},${by - 30} q10,20 0,40" stroke="#FFB547" stroke-width="5" fill="none" stroke-linecap="round"/>`;
    if (!hero) { s += pulse(77, 470, 60, t, '#FFB547'); s += lab(215, 300, 'مستشعر الحرارة', '#FFB547'); }
    else { s += lab(215, 300, 'مستشعر الحرارة', '#2EE6C5', eo(t / 0.5)); s += lab(740, 610, 'مروحة ذكية', '#6EC8FF', eo((t - 1.3) / 0.5)); s += lab(640, 190, 'جرس ذكي', '#FFB547', eo((t - 2.2) / 0.5)); }
    return s;
  };

  // ------------------------------------------------------------------ smart city (traffic light)
  SC.city = (t, st) => {
    const hero = st === 'hero';
    let s = sky('skc', '#8fd3ff', '#eaf7ff') + cloud(120 + 14 * Math.sin(t * 0.5), 80, 0.8);
    [[40, 200, 90, 240, '#9aa7c7'], [140, 140, 110, 300, '#b3bfdc'], [270, 220, 90, 220, '#8f9bbb'], [600, 170, 100, 270, '#a7b4d4'], [720, 230, 120, 210, '#8f9bbb']].forEach(([x, y, w, h, c]) => {
      s += `<rect x="${x}" y="${y}" width="${w}" height="${h}" rx="6" fill="${c}"/>`;
      for (let r = 0; r < Math.floor(h / 50); r++) for (let k = 0; k < Math.floor(w / 34); k++) s += `<rect x="${x + 10 + k * 32}" y="${y + 14 + r * 46}" width="18" height="24" rx="3" fill="#e7eeff" opacity="0.8"/>`; });
    s += `<rect x="0" y="440" width="876" height="40" fill="#9be08a"/><rect x="0" y="480" width="876" height="200" fill="#3d4454"/><rect x="0" y="680" width="876" height="56" fill="#9be08a"/>`;
    for (let i = 0; i < 9; i++) s += `<rect x="${i * 110 + 20}" y="576" width="60" height="10" rx="5" fill="#f5f7ff"/>`;
    for (let i = 0; i < 6; i++) s += `<rect x="${600 + i * 24}" y="486" width="14" height="188" fill="#f5f7ff" opacity="0.9"/>`;
    const cyc = 4.0, light = tt => { const p = ((tt % cyc) + cyc) % cyc; return p < 1.8 ? 'g' : p < 2.4 ? 'y' : 'r'; };
    const state = hero ? light(t) : 'off';
    s += `<rect x="560" y="250" width="12" height="230" fill="#4b5263"/><rect x="528" y="210" width="76" height="190" rx="16" fill="#23262e"/>`;
    [['r', '#ff4d4d', 245], ['y', '#ffcc33', 305], ['g', '#2fe07a', 365]].forEach(([k, c, y]) => {
      const lit = state === k;
      if (lit) s += `<circle cx="566" cy="${y}" r="40" fill="${c}" opacity="0.3"/>`;
      s += `<circle cx="566" cy="${y}" r="24" fill="${lit ? c : '#444a57'}"/>`; });
    // cars: drive right, stop at the line (front bumper at x=588, before the crossing) unless green, keep a gap
    const STOP = 588, V = 200, dt = 1 / 60, cols = ['#FF6FAE', '#6EC8FF', '#FFB547'];
    let xs = hero ? [150, -60, -280] : [170, 360, -400], mv = [false, false, false];
    if (hero) for (let k = 0, n = Math.floor(Math.max(0, t) / dt); k < n; k++) {
      const stp = light(k * dt), ord = [0, 1, 2].sort((a, b) => xs[b] - xs[a]);
      ord.forEach((i, j) => { let nx = xs[i] + V * dt;
        if (stp !== 'g' && xs[i] + 70 <= STOP && nx + 70 > STOP) nx = STOP - 70;
        if (j > 0) nx = Math.min(nx, xs[ord[j - 1]] - 165);
        mv[i] = nx > xs[i] + 0.01; xs[i] = Math.max(xs[i], nx);
        if (xs[i] > 1000) xs[i] -= 1400; });
    }
    xs.forEach((x, i) => { if (x > -100 && x < 980) s += car(x, 560, cols[i], t, hero && mv[i], 1); });
    s += board(780, 380, t, hero);
    if (!hero) { s += pulse(566, 305, 92, t, '#FFB547'); s += lab(566, 150, 'إشارة المرور', '#FFB547'); }
    else { s += lab(566, 150, state === 'r' ? 'أحمر: توقّف' : state === 'y' ? 'أصفر: استعدّ' : 'أخضر: انطلق', state === 'r' ? '#ff4d4d' : state === 'y' ? '#ffcc33' : '#2fe07a'); }
    return s;
  };

  // ------------------------------------------------------------------ weather station
  SC.weather = (t, st) => {
    const hero = st === 'hero';
    let s = sky('skw', '#8fc8ef', '#e3f2ff');
    const cx = (t * 40) % 1000 - 150;
    s += sun(790, 96, t, 44) + cloud(cx, 90, 1.1, '#f4f8ff') + cloud(cx + 380, 60, 0.9, '#f4f8ff');
    const rain = hero && t > 1.6;
    s += cloud(560, 150, 1.2, rain ? '#b9c4d8' : '#ffffff');
    if (rain) for (let k = 0; k < 14; k++) { const p = (t * 1.8 + k / 14) % 1; s += `<line x1="${560 + (k % 7) * 16}" y1="${200 + p * 220}" x2="${552 + (k % 7) * 16}" y2="${222 + p * 220}" stroke="#4fb3ff" stroke-width="5" stroke-linecap="round" opacity="${(1 - p).toFixed(2)}"/>`; }
    s += hills();
    s += `<rect x="296" y="200" width="12" height="420" fill="#7b8399"/>`;
    const sp = hero ? t * 600 : 30;
    s += `<g transform="rotate(${sp} 302 190)">` + [0, 120, 240].map(a => `<g transform="rotate(${a} 302 190)"><line x1="302" y1="190" x2="392" y2="190" stroke="#4b5263" stroke-width="7"/><path d="M392,166 a24,24 0 1 1 0,48 Z" fill="#FF6FAE" stroke="#c2185b" stroke-width="3"/></g>`).join('') + `</g><circle cx="302" cy="190" r="12" fill="#23262e"/>`;
    const va = hero ? 20 * Math.sin(t * 1.5) : 0;
    s += `<g transform="rotate(${va.toFixed(1)} 302 260)"><line x1="230" y1="260" x2="374" y2="260" stroke="#4b5263" stroke-width="6"/><path d="M374,260 l-24,-16 v32Z" fill="#2EE6C5"/><path d="M230,260 l-10,-20 h26 l-4,20 l4,20 h-26Z" fill="#FFB547"/></g>`;
    s += `<rect x="252" y="330" width="100" height="90" rx="10" fill="#fff" stroke="#0b1530" stroke-width="4"/>` + [0, 1, 2, 3].map(i => `<line x1="262" y1="${348 + i * 18}" x2="342" y2="${348 + i * 18}" stroke="#c7cfdf" stroke-width="5"/>`).join('');
    s += `<rect x="410" y="540" width="44" height="90" rx="8" fill="#cfe7ff" stroke="#0b1530" stroke-width="4"/><rect x="414" y="${(626 - (rain ? 40 * eo((t - 1.6) / 2) : 8)).toFixed(1)}" width="36" height="${(rain ? 40 * eo((t - 1.6) / 2) : 8).toFixed(1)}" fill="#4fb3ff"/>`;
    const temp = hero ? Math.round(25 - 4 * eo((t - 1.6) / 2)) : 25, wind = hero ? 12 + Math.round(6 * Math.abs(Math.sin(t))) : 0;
    s += `<rect x="560" y="420" width="250" height="170" rx="20" fill="#14213d" stroke="#2EE6C5" stroke-width="5"/>`;
    s += `<text x="685" y="485" text-anchor="middle" ${F} font-size="52" fill="#fff">${temp}°</text>`;
    s += `<text x="685" y="560" text-anchor="middle" ${F} font-size="34" fill="#2EE6C5">${hero ? 'رياح ' + wind : '--'}</text>`;
    s += board(120, 560, t, hero);
    if (!hero) { s += pulse(302, 375, 60, t, '#FFB547'); s += lab(300, 470, 'مستشعر الحرارة', '#FFB547'); }
    else { s += lab(150, 60, 'سرعة الرياح', '#FF6FAE', eo(t / 0.5)); s += lab(685, 640, 'شاشة الطقس', '#2EE6C5', eo((t - 0.8) / 0.5)); s += lab(432, 500, 'المطر', '#4fb3ff', eo((t - 2.0) / 0.5)); }
    return s;
  };

  // ------------------------------------------------------------------ smart car
  SC.car = (t, st) => {
    const hero = st === 'hero';
    let s = sky('skr', '#8fd3ff', '#eaf7ff') + cloud(120 + 14 * Math.sin(t * 0.5), 80, 0.8) + cloud(560, 60, 0.7) + hills();
    s += `<rect x="0" y="560" width="876" height="120" fill="#3d4454"/>` + [0, 1, 2, 3, 4, 5, 6, 7].map(i => `<rect x="${i * 120 + 20}" y="612" width="70" height="10" rx="5" fill="#f5f7ff"/>`).join('');
    const ox = 700;
    s += `<path d="M${ox - 40},600 L${ox},480 L${ox + 40},600Z" fill="#ff8a3d"/><rect x="${ox - 50}" y="596" width="100" height="16" rx="6" fill="#ff8a3d"/><rect x="${ox - 22}" y="520" width="44" height="14" fill="#fff"/><rect x="${ox - 30}" y="556" width="60" height="14" fill="#fff"/>`;
    let x = 180, near = false;
    if (hero) { x = Math.min(150 + 115 * Math.max(0, t), 470); near = x >= 469; }
    s += car(x, 600, '#FF6FAE', t, hero && !near, 1.15);
    const sx = x + 82;
    s += `<rect x="${sx - 6}" y="560" width="16" height="30" rx="6" fill="#14a38b"/><circle cx="${sx + 4}" cy="568" r="5" fill="#fff"/><circle cx="${sx + 4}" cy="582" r="5" fill="#fff"/>`;
    if (hero) for (let k = 0; k < 3; k++) { const p = (t * 1.6 + k / 3) % 1, r = 20 + p * (ox - sx - 50);
      s += `<path d="M${(sx + 14 + r).toFixed(1)},${(575 - r * 0.5).toFixed(1)} a${(r * 0.6).toFixed(1)},${(r * 0.5).toFixed(1)} 0 0 1 0,${r.toFixed(1)}" stroke="${near ? '#ff4d4d' : '#2EE6C5'}" stroke-width="5" fill="none" opacity="${(1 - p).toFixed(2)}"/>`; }
    if (near) s += `<circle cx="${x}" cy="470" r="34" fill="#ff4d4d"/><text x="${x}" y="486" text-anchor="middle" ${F} font-size="46" fill="#fff">!</text>`;
    if (!hero) { s += pulse(sx + 4, 575, 30, t, '#FFB547'); s += lab(sx + 20, 470, 'مستشعر المسافة', '#FFB547'); }
    else { s += lab(sx, 380, near ? 'توقّفت قبل العائق!' : 'المسافة آمنة', near ? '#ff4d4d' : '#2EE6C5'); }
    return s;
  };

  // ------------------------------------------------------------------ shared indoor helpers (episodes 8-12)
  function room(id, top = '#eaf4ff', bot = '#cfe2f6', floor = '#e8d3b0') {
    let s = `<defs><linearGradient id="${id}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="${top}"/><stop offset="1" stop-color="${bot}"/></linearGradient></defs>` +
      `<rect width="876" height="736" fill="url(#${id})"/><rect x="0" y="560" width="876" height="176" fill="${floor}"/>`;
    for (let i = 0; i < 9; i++) s += `<line x1="${i * 120}" y1="560" x2="${i * 120 - 70}" y2="736" stroke="#000" stroke-opacity="0.07" stroke-width="4"/>`;
    return s + `<rect x="0" y="550" width="876" height="12" fill="#000" fill-opacity="0.12"/>`;
  }
  function win(x, y, w, h) {
    return `<rect x="${x}" y="${y}" width="${w}" height="${h}" rx="12" fill="#9fd8ff" stroke="#fff" stroke-width="10"/>` +
      `<line x1="${x + w / 2}" y1="${y}" x2="${x + w / 2}" y2="${y + h}" stroke="#fff" stroke-width="8"/><line x1="${x}" y1="${y + h / 2}" x2="${x + w}" y2="${y + h / 2}" stroke="#fff" stroke-width="8"/>` +
      cloud(x + 20, y + 40, 0.45);
  }
  function wire(x1, y1, x2, y2, col = '#0e1530') {
    return `<path d="M${x1},${y1} C${x1},${(y1 + y2) / 2 + 40} ${x2},${(y1 + y2) / 2 - 40} ${x2},${y2}" stroke="${col}" stroke-width="6" fill="none" stroke-linecap="round"/>`;
  }
  // an arm coming in from the right edge, hand at (x, y); holding a crumpled paper ball or not
  function arm(x, y, holding) {
    let s = `<path d="M${x + 150},${y + 18} L960,${y + 60}" stroke="#4C97FF" stroke-width="74" stroke-linecap="round"/>` +
            `<path d="M${x + 20},${y + 6} L${x + 160},${y + 20}" stroke="#f1c27d" stroke-width="52" stroke-linecap="round"/>` +
            `<circle cx="${x}" cy="${y}" r="38" fill="#f1c27d"/>`;
    for (let k = 0; k < 4; k++) s += `<ellipse cx="${x - 30}" cy="${y - 24 + k * 16}" rx="16" ry="9" fill="#e9b36a"/>`;
    if (holding) s += `<g transform="translate(${x - 44} ${y + 26})"><circle r="26" fill="#fdfdfd" stroke="#b8c2d6" stroke-width="3"/>` +
                      `<path d="M-14,-6 l9,7 l7,-9 l10,8 M-12,9 l11,-4 l8,6" stroke="#b8c2d6" stroke-width="3" fill="none"/></g>`;
    return s;
  }

  // ------------------------------------------------------------------ smart bin (lid opens when a hand comes near)
  SC.bin = (t, st) => {
    const hero = st === 'hero';
    let s = room('rmb') + win(90, 90, 190, 150);
    s += `<rect x="640" y="150" width="150" height="190" rx="14" fill="#fff" stroke="#9fb4d6" stroke-width="5"/>` +
         `<path d="M715,190 l34,58 h-68Z" fill="none" stroke="#2fb36b" stroke-width="9" stroke-linejoin="round"/>` +
         `<rect x="668" y="276" width="94" height="12" rx="6" fill="#d7e1f0"/><rect x="684" y="300" width="62" height="12" rx="6" fill="#d7e1f0"/>`;
    // timeline (hero): the hand comes in, the lid opens, the paper drops in, the hand leaves, the lid closes
    const hx = hero ? 980 - 400 * eo((t - 0.2) / 1.0) + 400 * eo((t - 2.3) / 0.8) : 980;
    const open = hero ? eo((t - 1.05) / 0.45) * (1 - eo((t - 3.3) / 0.45)) : 0;
    const near = hero && hx < 700 && t < 3.3;
    const drop = hero ? clamp((t - 1.6) / 0.6) : 0, holding = hero && t < 1.6;
    // the paper ball falling inside (drawn before the body, so the bin front hides it once it is in)
    if (hero && t >= 1.6 && drop < 1) { const px = 536 - 80 * drop, py = 286 + 150 * drop * drop;
      s += `<circle cx="${px.toFixed(1)}" cy="${py.toFixed(1)}" r="26" fill="#fdfdfd" stroke="#b8c2d6" stroke-width="3"/>`; }
    // bin body
    s += `<path d="M330,340 L560,340 L540,620 L350,620Z" fill="#2fb36b"/>` +
         [0, 1, 2, 3].map(i => `<line x1="${376 + i * 46}" y1="380" x2="${380 + i * 43}" y2="590" stroke="#23935a" stroke-width="10" stroke-linecap="round"/>`).join('') +
         `<rect x="345" y="612" width="200" height="16" rx="8" fill="#1d7a4b"/>`;
    // lid, hinged at its left end
    s += `<g transform="rotate(${(-78 * open).toFixed(1)} 320 330)"><rect x="316" y="310" width="258" height="34" rx="14" fill="#23935a"/>` +
         `<rect x="410" y="300" width="70" height="14" rx="7" fill="#1d7a4b"/>` +
         `<rect x="472" y="318" width="64" height="22" rx="5" fill="#1f5fb8"/><circle cx="488" cy="329" r="8" fill="#dfe6f2"/><circle cx="520" cy="329" r="8" fill="#dfe6f2"/></g>`;
    // sensor waves while the hand is near
    if (near) for (let k = 0; k < 3; k++) { const p = (t * 1.6 + k / 3) % 1, r = 18 + p * 90;
      s += `<path d="M${(536 + r * 0.6).toFixed(1)},${(300 - r * 0.7).toFixed(1)} a${(r * 0.8).toFixed(1)},${(r * 0.6).toFixed(1)} 0 0 1 ${(r * 0.9).toFixed(1)},${(r * 0.5).toFixed(1)}" stroke="#2EE6C5" stroke-width="5" fill="none" opacity="${(1 - p).toFixed(2)}"/>`; }
    s += wire(160, 600, 350, 600) + board(160, 640, t, hero);
    if (hero) s += arm(hx, 236, holding);
    if (!hero) { s += pulse(504, 329, 30, t, '#FFB547'); s += lab(504, 238, 'مستشعر الاقتراب', '#FFB547'); }
    else {
      s += lab(445, 60, 'مستشعر الاقتراب', '#2EE6C5', eo(t / 0.5));
      if (t > 2.3) s += lab(700, 450, 'نظيف وبلا لمس!', '#2EE6C5', eo((t - 2.3) / 0.5));
      else if (open > 0.6) s += lab(700, 450, 'الغطاء يفتح وحده', '#FFB547', eo((t - 1.4) / 0.4));
    }
    return s;
  };

  // ------------------------------------------------------------------ smart parking (counts the free places)
  function carTop(x, y, col, ang) {
    return `<g transform="translate(${x.toFixed(1)} ${y.toFixed(1)}) rotate(${ang.toFixed(1)})">` +
      `<rect x="-38" y="-62" width="76" height="124" rx="22" fill="${col}"/>` +
      `<path d="M-30,-30 Q0,-46 30,-30 L26,-10 L-26,-10Z" fill="#cfefff"/><path d="M-26,34 L26,34 L30,46 Q0,54 -30,46Z" fill="#cfefff"/>` +
      `<rect x="-26" y="-8" width="52" height="40" rx="8" fill="#000" fill-opacity="0.12"/>` +
      `<rect x="-44" y="-44" width="8" height="22" rx="3" fill="#222"/><rect x="36" y="-44" width="8" height="22" rx="3" fill="#222"/>` +
      `<rect x="-44" y="24" width="8" height="22" rx="3" fill="#222"/><rect x="36" y="24" width="8" height="22" rx="3" fill="#222"/>` +
      `<circle cx="-22" cy="-60" r="6" fill="#fff59d"/><circle cx="22" cy="-60" r="6" fill="#fff59d"/></g>`;
  }
  SC.parking = (t, st) => {
    const hero = st === 'hero';
    let s = `<rect width="876" height="736" fill="#4a5160"/><rect x="0" y="0" width="876" height="96" fill="#8fd17a"/><rect x="0" y="672" width="876" height="64" fill="#8fd17a"/>`;
    [70, 190, 330, 470, 610, 760].forEach((x, i) => { s += `<circle cx="${x}" cy="${46 + (i % 2) * 10}" r="${34 + (i % 3) * 6}" fill="#4caf50"/><circle cx="${x - 12}" cy="${36 + (i % 2) * 10}" r="12" fill="#66c46a"/>`; });
    const BX = [135, 295, 455, 615];          // bay centres
    for (let i = 0; i <= 4; i++) s += `<rect x="${55 + i * 160 - 4}" y="140" width="8" height="250" fill="#f5f7ff"/>`;
    s += `<rect x="51" y="386" width="648" height="8" fill="#f5f7ff"/>`;
    for (let i = 0; i < 8; i++) s += `<rect x="${i * 115 + 10}" y="566" width="64" height="10" rx="5" fill="#f5f7ff" opacity="0.9"/>`;
    // cars: two parked; in the hero two more arrive (road -> turn -> into the bay)
    const cars = [{ x: BX[0], y: 265, a: 0, c: '#6EC8FF' }, { x: BX[2], y: 265, a: 0, c: '#9b8cff' }];
    const arrive = (bx, t0, col) => {
      if (!hero || t < t0) return null;
      const u1 = clamp((t - t0) / 1.0), u2 = clamp((t - t0 - 1.0) / 0.35), u3 = clamp((t - t0 - 1.35) / 0.7);
      const x = -120 + (bx - -120) * eo(u1), y = 600 - 335 * eo(u3) - 20 * u2;
      return { x, y, a: 90 - 90 * eo(u2), c: col };
    };
    const A = arrive(BX[1], 0.5, '#FF6FAE'), B = arrive(BX[3], 2.3, '#FFB547');
    if (A) cars.push(A); if (B) cars.push(B);
    const occ = BX.map(bx => cars.some(c => Math.abs(c.x - bx) < 30 && c.y < 330));
    const free = occ.filter(o => !o).length;
    cars.forEach(c => { s += carTop(c.x, c.y, c.c, c.a); });
    // one sensor per bay
    BX.forEach((bx, i) => { const col = !hero ? (i === 1 ? '#FFB547' : '#8a93a6') : occ[i] ? '#ff4d4d' : '#2fe07a';
      if (hero) s += `<circle cx="${bx}" cy="122" r="26" fill="${col}" opacity="0.3"/>`;
      s += `<rect x="${bx - 22}" y="104" width="44" height="36" rx="8" fill="#23262e"/><circle cx="${bx}" cy="122" r="11" fill="${col}"/>`; });
    // the sign
    s += `<rect x="770" y="250" width="12" height="160" fill="#7b8399"/><rect x="712" y="120" width="128" height="160" rx="16" fill="#14213d" stroke="${!hero ? '#5b6478' : free ? '#2fe07a' : '#ff4d4d'}" stroke-width="5"/>`;
    s += `<text x="776" y="164" text-anchor="middle" ${F} font-size="24" fill="#cfd8ee">أماكن</text><text x="776" y="192" text-anchor="middle" ${F} font-size="24" fill="#cfd8ee">فارغة</text>`;
    s += hero ? (free ? `<text x="776" y="262" text-anchor="middle" ${F} font-size="72" fill="#2fe07a">${free}</text>`
                      : `<text x="776" y="250" text-anchor="middle" ${F} font-size="34" fill="#ff4d4d">ممتلئ</text>`)
              : `<text x="776" y="258" text-anchor="middle" ${F} font-size="60" fill="#5b6478">--</text>`;
    s += wire(800, 640, 776, 410, '#23262e') + board(800, 688, t, hero);
    if (!hero) { s += pulse(BX[1], 122, 26, t, '#FFB547'); s += lab(295, 470, 'مستشعر لكل موقف', '#FFB547'); }
    else { s += lab(380, 470, free ? 'العدّاد يتغيّر وحده' : 'الموقف ممتلئ!', free ? '#2fe07a' : '#ff4d4d', eo((t - 0.4) / 0.5)); }
    return s;
  };

  // ------------------------------------------------------------------ smart pet feeder (food on time)
  function catDraw(x, y, awake, t, eating) {
    const sw = 14 * Math.sin(t * 3), bob = eating ? 8 * Math.abs(Math.sin(t * 5)) : 0, col = '#f4a261', dk = '#d9843f';
    let s = `<path d="M${x + 70},${y + 10} Q${x + 130},${y - 10} ${x + 120 + sw},${y - 70}" stroke="${col}" stroke-width="18" fill="none" stroke-linecap="round"/>`;
    s += `<ellipse cx="${x}" cy="${y + 14}" rx="86" ry="52" fill="${col}"/><path d="M${x - 30},${y - 30} q20,30 0,80 M${x + 10},${y - 34} q20,30 0,86" stroke="${dk}" stroke-width="8" fill="none" opacity="0.6"/>`;
    const hx = x - 86, hy = y - 30 + bob;
    s += `<path d="M${hx - 34},${hy - 22} l8,-42 l26,28Z M${hx + 34},${hy - 22} l-8,-42 l-26,28Z" fill="${col}"/>`;
    s += `<circle cx="${hx}" cy="${hy}" r="44" fill="${col}"/>`;
    if (awake) s += `<circle cx="${hx - 16}" cy="${hy - 6}" r="8" fill="#1d1d1d"/><circle cx="${hx + 16}" cy="${hy - 6}" r="8" fill="#1d1d1d"/><circle cx="${hx - 14}" cy="${hy - 9}" r="3" fill="#fff"/><circle cx="${hx + 18}" cy="${hy - 9}" r="3" fill="#fff"/>`;
    else s += `<path d="M${hx - 24},${hy - 4} q8,8 16,0 M${hx + 8},${hy - 4} q8,8 16,0" stroke="#1d1d1d" stroke-width="5" fill="none" stroke-linecap="round"/>`;
    s += `<path d="M${hx - 6},${hy + 10} h12 l-6,7Z" fill="#ff8fa3"/>`;
    [-1, 1].forEach(d => { s += `<path d="M${hx + d * 12},${hy + 16} l${d * 40},-6 M${hx + d * 12},${hy + 22} l${d * 40},6" stroke="#7a4b20" stroke-width="3"/>`; });
    if (!awake) for (let k = 0; k < 3; k++) { const p = (t * 0.6 + k / 3) % 1;
      s += `<text x="${hx + 40 + p * 50}" y="${hy - 50 - p * 70}" ${F} font-size="${24 + k * 6}" fill="#5b6478" opacity="${(1 - p).toFixed(2)}">z</text>`; }
    return s;
  }
  SC.feeder = (t, st) => {
    const hero = st === 'hero';
    let s = room('rmf', '#fff4e0', '#ffe3bf', '#e7c9a0');
    const time = hero && t >= 0.8 ? '8:00' : hero ? '7:59' : '7:45', ring = hero && t >= 0.8 && t < 2.2;
    s += `<rect x="70" y="80" width="200" height="96" rx="18" fill="#14213d" stroke="${ring ? '#2EE6C5' : '#5b6478'}" stroke-width="5"/>` +
         `<text x="170" y="148" text-anchor="middle" font-family="Grotesk" font-weight="500" font-size="56" fill="${ring && Math.floor(t * 4) % 2 ? '#2EE6C5' : '#fff'}">${time}</text>`;
    // feeder: hopper, motor with a gear, chute, bowl
    const level = hero ? 1 - 0.25 * clamp((t - 0.9) / 1.4) : 1;
    s += `<rect x="300" y="${(330 - 150 * level).toFixed(1)}" width="140" height="${(150 * level).toFixed(1)}" fill="#b5651d" opacity="0.85"/>`;
    for (let k = 0; k < 14; k++) s += `<circle cx="${312 + (k * 37) % 120}" cy="${(326 - (k * 23) % Math.max(10, 140 * level)).toFixed(1)}" r="8" fill="#8a4b14"/>`;
    s += `<rect x="296" y="170" width="148" height="164" rx="16" fill="#cfefff" fill-opacity="0.35" stroke="#7aa7d6" stroke-width="5"/><rect x="290" y="156" width="160" height="22" rx="10" fill="#7aa7d6"/>`;
    s += `<rect x="286" y="334" width="168" height="84" rx="14" fill="#3b4a6b"/>`;
    const ga = hero && t >= 0.9 && t < 2.3 ? t * 360 : 0;
    s += `<g transform="rotate(${ga.toFixed(1)} 370 376)">` + [0, 45, 90, 135, 180, 225, 270, 315].map(a => `<rect x="364" y="342" width="12" height="16" rx="3" fill="#FFB547" transform="rotate(${a} 370 376)"/>`).join('') +
         `<circle cx="370" cy="376" r="26" fill="#FFB547"/><circle cx="370" cy="376" r="9" fill="#3b4a6b"/></g>`;
    s += `<path d="M454,392 L560,520" stroke="#7aa7d6" stroke-width="30" stroke-linecap="round"/><path d="M454,392 L560,520" stroke="#cfefff" stroke-width="18" stroke-linecap="round"/>`;
    // falling kibble
    if (hero) for (let k = 0; k < 10; k++) { const p = (t - 1.0 - k * 0.12) / 0.5; if (p > 0 && p < 1) {
      s += `<circle cx="${(458 + 104 * p).toFixed(1)}" cy="${(396 + 128 * p + 40 * p * p).toFixed(1)}" r="8" fill="#8a4b14"/>`; } }
    const pile = hero ? clamp((t - 1.3) / 1.2) : 0;
    s += `<ellipse cx="575" cy="600" rx="${(10 + 56 * pile).toFixed(1)}" ry="${(4 + 16 * pile).toFixed(1)}" fill="#8a4b14"/>`;
    s += `<path d="M495,590 L655,590 L635,640 L515,640Z" fill="#ff6fae"/><ellipse cx="575" cy="590" rx="80" ry="14" fill="#ff8fc0"/>`;
    // the cat: asleep, then wakes and comes to eat
    const awake = hero && t > 1.4, cx = hero ? 790 - 70 * eo((t - 1.6) / 1.0) : 790;
    s += catDraw(cx, 560, awake, t, hero && t > 2.7);
    s += wire(160, 600, 300, 380) + board(160, 640, t, hero);
    if (!hero) { s += pulse(370, 376, 40, t, '#FFB547'); s += lab(370, 470, 'المحرّك والمؤقّت', '#FFB547'); }
    else {
      s += lab(570, 110, 'الثامنة: وقت الطعام!', '#2EE6C5', eo((t - 0.8) / 0.4));
      if (t > 2.6) s += lab(680, 300, 'في موعده تماماً', '#FFB547', eo((t - 2.6) / 0.5));
    }
    return s;
  };

  // ------------------------------------------------------------------ recycling sorter (by colour)
  const ITEM = { b: '#3FA3FF', g: '#2fb36b', y: '#FFC93C' }, ITEM_AR = { b: 'أزرق', g: 'أخضر', y: 'أصفر' };
  function item(k, x, y) {
    if (k === 'b') return `<rect x="${x - 16}" y="${y - 52}" width="32" height="52" rx="10" fill="${ITEM.b}"/><rect x="${x - 7}" y="${y - 64}" width="14" height="14" rx="3" fill="#1f6fd1"/><rect x="${x - 16}" y="${y - 36}" width="32" height="12" fill="#fff" opacity="0.6"/>`;
    if (k === 'g') return `<rect x="${x - 20}" y="${y - 46}" width="40" height="46" rx="12" fill="${ITEM.g}" opacity="0.92"/><rect x="${x - 16}" y="${y - 56}" width="32" height="12" rx="4" fill="#1d7a4b"/><rect x="${x - 12}" y="${y - 38}" width="8" height="26" rx="4" fill="#fff" opacity="0.5"/>`;
    return `<rect x="${x - 18}" y="${y - 50}" width="36" height="50" rx="6" fill="${ITEM.y}"/><ellipse cx="${x}" cy="${y - 50}" rx="18" ry="6" fill="#e0a800"/><rect x="${x - 18}" y="${y - 32}" width="36" height="10" fill="#d6492f"/>`;
  }
  SC.sorter = (t, st) => {
    const hero = st === 'hero';
    let s = room('rms') + win(80, 70, 170, 130);
    const BIN = { b: 560, g: 690, y: 815 }, BY = 540, P = [612, 336], V = 330, X0 = 50, X1 = 600, SX = 410;
    // conveyor
    s += `<rect x="40" y="330" width="560" height="34" rx="17" fill="#2d3446"/>`;
    const off = hero ? (t * V) % 40 : 0;
    for (let k = 0; k < 15; k++) { const x = 60 + ((k * 40 + off) % 540); s += `<rect x="${x.toFixed(1)}" y="334" width="18" height="6" rx="3" fill="#5b6478"/>`; }
    [70, 320, 570].forEach(x => { s += `<circle cx="${x}" cy="347" r="15" fill="#5b6478"/><circle cx="${x}" cy="347" r="5" fill="#23262e"/>`; });
    s += `<rect x="90" y="364" width="14" height="196" fill="#5b6478"/><rect x="520" y="364" width="14" height="196" fill="#5b6478"/>`;
    // colour sensor above the belt
    const items = 'bgybgy'.split('').map((k, i) => ({ k, t0: 0.15 + i * 0.85 }));
    let under = null, count = { b: 0, g: 0, y: 0 }, next = null, drawn = '';
    if (hero) items.forEach(it => {
      const u = t - it.t0, travel = (X1 - X0) / V;
      if (u < 0) return;
      if (u < travel) { const x = X0 + V * u; drawn += item(it.k, x, 330); if (Math.abs(x - SX) < 34) under = it.k; if (!next) next = it.k; }
      else if (u < travel + 0.55) { const p = (u - travel) / 0.55, x = P[0] + (BIN[it.k] - P[0]) * p, y = P[1] + (BY - P[1]) * p * p;
        drawn += item(it.k, x, y); if (!next) next = it.k; }
      else count[it.k]++;
    });
    if (!hero) { drawn = item('g', SX, 330) + item('b', 200, 330); under = null; }
    const beam = hero && under ? ITEM[under] : '#ffffff';
    s += `<path d="M${SX - 16},244 L${SX - 44},316 L${SX + 44},316 L${SX + 16},244Z" fill="${beam}" opacity="${hero && under ? 0.45 : 0.18}"/>`;
    s += `<rect x="${SX - 44}" y="190" width="88" height="56" rx="12" fill="#14213d"/><circle cx="${SX}" cy="232" r="13" fill="#6EC8FF"/><circle cx="${SX}" cy="232" r="5" fill="#fff"/>` +
         `<rect x="${SX - 6}" y="120" width="12" height="70" fill="#7b8399"/>`;
    // diverter at the end of the belt points to the right bin
    const ang = k => Math.atan2(BY - P[1], BIN[k] - P[0]) * 180 / Math.PI;
    const a = hero && next ? ang(next) : 75;
    s += `<g transform="rotate(${a.toFixed(1)} ${P[0]} ${P[1]})"><rect x="${P[0]}" y="${P[1] - 8}" width="130" height="16" rx="8" fill="#FF6FAE"/></g><circle cx="${P[0]}" cy="${P[1]}" r="14" fill="#c2185b"/>`;
    s += drawn;
    // bins
    [['b', 'بلاستيك'], ['g', 'زجاج'], ['y', 'معادن']].forEach(([k, nm]) => { const x = BIN[k];
      s += `<path d="M${x - 58},${BY} L${x + 58},${BY} L${x + 48},${BY + 150} L${x - 48},${BY + 150}Z" fill="${ITEM[k]}"/><rect x="${x - 64}" y="${BY - 10}" width="128" height="18" rx="8" fill="#000" fill-opacity="0.18"/>` +
           `<text x="${x}" y="${BY + 70}" text-anchor="middle" ${F} font-size="26" fill="#fff">${nm}</text>` +
           (hero ? `<text x="${x}" y="${BY + 128}" text-anchor="middle" font-family="Grotesk" font-weight="500" font-size="40" fill="#fff">${count[k]}</text>` : ''); });
    s += board(200, 640, t, hero);
    if (!hero) { s += pulse(SX, 220, 44, t, '#FFB547'); s += lab(SX, 90, 'مستشعر الألوان', '#FFB547'); }
    else { s += lab(SX, 90, under ? 'اللون: ' + ITEM_AR[under] : 'مستشعر الألوان', under ? ITEM[under] : '#2EE6C5');
           if (t > 2.0) s += lab(690, 180, 'كل قطعة إلى صندوقها', '#FFB547', eo((t - 2.0) / 0.5), 30); }
    return s;
  };

  // ------------------------------------------------------------------ solar tracker (turns towards the sun)
  SC.solar = (t, st) => {
    const hero = st === 'hero';
    const u = hero ? clamp(t / 4.6) : 0.18, th = (160 - 140 * u) * Math.PI / 180;
    const sx = 438 + 320 * Math.cos(th), sy = 400 - 300 * Math.sin(th);
    let s = sky('sko', '#7cc8ff', '#e6f6ff') + cloud(60 + (t * 25) % 900, 170, 0.7) + cloud(500 + 15 * Math.sin(t), 230, 0.6);
    s += sun(sx, sy, t, 46) + hills();
    // panel on a pivot, tilted towards the sun (it lags a little)
    const PX = 438, PY = 430, want = (Math.atan2(sy - PY, sx - PX) * 180 / Math.PI) + 90;
    const tilt = hero ? Math.max(-55, Math.min(55, want)) : 0;
    if (hero) for (let k = 0; k < 3; k++) s += `<line x1="${sx.toFixed(1)}" y1="${sy.toFixed(1)}" x2="${(PX - 60 + k * 60).toFixed(1)}" y2="${PY}" stroke="#FFD54A" stroke-width="6" stroke-dasharray="14 12" stroke-dashoffset="${(-t * 60).toFixed(1)}" opacity="0.7"/>`;
    s += `<rect x="${PX - 10}" y="${PY}" width="20" height="170" fill="#7b8399"/><rect x="${PX - 60}" y="596" width="120" height="22" rx="10" fill="#5b6478"/>`;
    s += `<g transform="rotate(${tilt.toFixed(1)} ${PX} ${PY})"><rect x="${PX - 150}" y="${PY - 70}" width="300" height="70" rx="8" fill="#1c3f8a" stroke="#cfd8ee" stroke-width="5"/>` +
         [1, 2, 3, 4, 5].map(i => `<line x1="${PX - 150 + i * 50}" y1="${PY - 70}" x2="${PX - 150 + i * 50}" y2="${PY}" stroke="#7aa3ff" stroke-width="2"/>`).join('') +
         `<line x1="${PX - 150}" y1="${PY - 35}" x2="${PX + 150}" y2="${PY - 35}" stroke="#7aa3ff" stroke-width="2"/>` +
         `<circle cx="${PX - 150}" cy="${PY - 86}" r="13" fill="#ff8a3d" stroke="#fff" stroke-width="3"/><circle cx="${PX + 150}" cy="${PY - 86}" r="13" fill="#ff8a3d" stroke="#fff" stroke-width="3"/></g>`;
    s += `<circle cx="${PX}" cy="${PY}" r="14" fill="#23262e"/>`;
    // battery
    const pct = hero ? Math.round(20 + 80 * eo((t - 0.4) / 4.0)) : 20;
    s += `<rect x="700" y="500" width="130" height="70" rx="12" fill="#fff" stroke="#0b1530" stroke-width="5"/><rect x="830" y="522" width="12" height="26" rx="4" fill="#0b1530"/>` +
         `<rect x="708" y="508" width="${(114 * pct / 100).toFixed(1)}" height="54" rx="8" fill="${pct < 40 ? '#FFB547' : '#2fe07a'}"/>` +
         `<text x="765" y="616" text-anchor="middle" font-family="Grotesk" font-weight="500" font-size="40" fill="#0b1530">${pct}%</text>`;
    s += wire(PX + 10, 560, 700, 540) + board(110, 680, t, hero);
    if (!hero) { s += pulse(PX - 150, PY - 86, 24, t, '#FFB547'); s += pulse(PX + 150, PY - 86, 24, t + 0.3, '#FFB547'); s += lab(438, 250, 'مستشعرا الضوء', '#FFB547'); }
    else { s += lab(230, 590, 'يلتفت نحو الشمس', '#2EE6C5', eo((t - 0.3) / 0.5)); if (pct > 60) s += lab(700, 440, 'البطارية تُشحن', '#2fe07a', eo((t - 2.2) / 0.5), 30); }
    return s;
  };

  // ------------------------------------------------------------------ smart greenhouse: the roof window opens and the fan starts when it gets hot
  function fan(x, y, r, ang) {
    let s = `<circle cx="${x}" cy="${y}" r="${r}" fill="#e8f4ff" stroke="#0b1530" stroke-width="4"/>`;
    for (let i = 0; i < 3; i++) s += `<ellipse cx="${x}" cy="${(y - r * 0.45).toFixed(1)}" rx="${(r * 0.24).toFixed(1)}" ry="${(r * 0.5).toFixed(1)}" fill="#6EC8FF" transform="rotate(${(ang + i * 120).toFixed(1)} ${x} ${y})"/>`;
    return s + `<circle cx="${x}" cy="${y}" r="${(r * 0.18).toFixed(1)}" fill="#0b1530"/>`;
  }
  SC.greenhouse = (t, st) => {
    const hero = st === 'hero';
    const temp = hero ? Math.round(t < 1.2 ? 25 + 9 * eo(t / 1.2) : 34 - 7 * eo((t - 1.7) / 2.3)) : 25;
    const on = hero && t > 1.2, open = hero ? eo((t - 1.2) / 0.6) : 0, heat = hero ? clamp(t / 0.6) * (1 - eo((t - 1.8) / 1.6)) : 0;
    let s = hero ? sky('skgh', '#7cc8ff', mix('e6f6ff', 'ffd9a0', heat)) : sky('skgb', '#7cc8ff', '#e6f6ff');
    s += cloud(560 + 14 * Math.sin(t * 0.5), 70, 0.7) + sun(120, 105, t, 52 + 8 * heat) + hills();
    s += `<rect x="0" y="596" width="876" height="140" fill="#74c463"/>`;
    s += `<rect x="150" y="300" width="550" height="300" fill="#bfe9ff" fill-opacity="0.55" stroke="#ffffff" stroke-width="8"/>`;
    s += `<path d="M150,300 L425,150 L700,300Z" fill="#bfe9ff" fill-opacity="0.5" stroke="#ffffff" stroke-width="8" stroke-linejoin="round"/>`;
    [260, 370, 480, 590].forEach(x => { s += `<line x1="${x}" y1="300" x2="${x}" y2="600" stroke="#ffffff" stroke-width="5"/>`; });
    s += `<line x1="150" y1="450" x2="700" y2="450" stroke="#ffffff" stroke-width="5"/><line x1="425" y1="150" x2="425" y2="300" stroke="#ffffff" stroke-width="5"/>`;
    // hot air leaving through the open roof window (drawn behind the panel)
    if (open > 0.3) for (let k = 0; k < 3; k++) { const p = (t * 0.9 + k / 3) % 1, x0 = 505 + k * 45, y0 = 150 + 0.545 * (x0 - 425) - 12 - p * 90;
      s += `<path d="M${x0},${y0.toFixed(1)} q8,-12 0,-24 q-8,-12 0,-24" stroke="#ff8a3d" stroke-width="6" fill="none" stroke-linecap="round" opacity="${((1 - p) * open).toFixed(2)}"/>`; }
    // roof window, hinged at its upper end
    const A = [470, 174.5], B = [620, 256.3], n = [0.4792, -0.8777], th = 16, P = (q, k) => `${(q[0] + n[0] * k).toFixed(1)},${(q[1] + n[1] * k).toFixed(1)}`;
    s += `<path d="M${A[0]},${A[1]} L${B[0]},${B[1]}" stroke="#0b1530" stroke-opacity="${(0.2 + 0.5 * open).toFixed(2)}" stroke-width="12"/>`;
    s += `<g transform="rotate(${(-34 * open).toFixed(1)} ${A[0]} ${A[1]})"><path d="M${A[0]},${A[1]} L${B[0]},${B[1]} L${P(B, th)} L${P(A, th)}Z" fill="#2EE6C5" stroke="#0b1530" stroke-width="4" stroke-linejoin="round"/></g>`;
    // fan on the right wall
    const FX = 640, FY = 400;
    s += `<rect x="${FX + 36}" y="${FY - 6}" width="${700 - FX - 36}" height="12" fill="#7b8399"/>` + fan(FX, FY, 40, on ? t * 900 : 20);
    if (on) for (let k = 0; k < 3; k++) { const p = (t * 1.2 + k / 3) % 1;
      s += `<path d="M${(FX - 56 - p * 90).toFixed(1)},${FY - 26 + k * 26} q-20,-10 -40,0" stroke="#6EC8FF" stroke-width="5" fill="none" opacity="${(1 - p).toFixed(2)}" stroke-linecap="round"/>`; }
    // soil and plants
    s += `<rect x="270" y="565" width="360" height="35" rx="10" fill="#8b5a2b"/>`;
    [330, 440, 550].forEach((x, i) => { s += plant(x, 568, 0.95, t, i); });
    if (heat > 0.02) for (let k = 0; k < 4; k++) { const p = (t * 0.8 + k / 4) % 1, x0 = 290 + k * 90;
      s += `<path d="M${x0},${(540 - p * 160).toFixed(1)} q10,-14 0,-28 q-10,-14 0,-28" stroke="#ff8a3d" stroke-width="5" fill="none" stroke-linecap="round" opacity="${(heat * (1 - p) * 0.8).toFixed(2)}"/>`; }
    // temperature display and sensor on the left wall
    s += `<rect x="168" y="322" width="124" height="74" rx="14" fill="#fff" stroke="#0b1530" stroke-width="4"/>` +
         `<text x="230" y="375" text-anchor="middle" font-family="Grotesk" font-weight="700" font-size="44" fill="${temp > 30 ? '#e03131' : '#0b1530'}">${temp}°</text>`;
    s += `<line x1="230" y1="396" x2="230" y2="430" stroke="#0e1530" stroke-width="5"/><rect x="212" y="430" width="36" height="28" rx="8" fill="#14213d"/><circle cx="230" cy="444" r="7" fill="${hero ? '#2EE6C5' : '#3b4a6b'}"/>`;
    s += wire(700, 560, 760, 640) + board(800, 668, t, hero);
    if (!hero) { s += pulse(230, 444, 30, t, '#FFB547'); s += lab(250, 255, 'مستشعر الحرارة', '#FFB547'); }
    else { s += lab(752, 62, 'النافذة تُفتح', '#FFB547', eo((t - 1.4) / 0.5), 30); s += lab(560, 322, 'المروحة تعمل', '#6EC8FF', eo((t - 1.7) / 0.5), 30);
           if (t > 2.6) s += lab(255, 255, 'الجوّ يعتدل', '#2EE6C5', eo((t - 2.6) / 0.5), 30); }
    return s;
  };

  // ------------------------------------------------------------------ smart door: opens for the right card, closes by itself
  function handCard(x, y) {
    let s = `<path d="M${x + 150},${y + 18} L960,${y + 60}" stroke="#4C97FF" stroke-width="74" stroke-linecap="round"/>` +
            `<path d="M${x + 20},${y + 6} L${x + 160},${y + 20}" stroke="#f1c27d" stroke-width="52" stroke-linecap="round"/>`;
    s += `<g transform="rotate(-8 ${x - 40} ${y})"><rect x="${x - 98}" y="${y - 34}" width="106" height="68" rx="10" fill="#2f6fde" stroke="#fff" stroke-width="4"/>` +
         `<rect x="${x - 84}" y="${y - 20}" width="26" height="20" rx="4" fill="#FFC93C"/><rect x="${x - 84}" y="${y + 12}" width="60" height="7" rx="3" fill="#fff" opacity="0.7"/></g>`;
    s += `<circle cx="${x}" cy="${y}" r="38" fill="#f1c27d"/>`;
    for (let k = 0; k < 4; k++) s += `<ellipse cx="${x - 30}" cy="${y - 24 + k * 16}" rx="16" ry="9" fill="#e9b36a"/>`;
    return s;
  }
  SC.door = (t, st) => {
    const hero = st === 'hero', cid = hero ? 'drch' : 'drcb';
    const hx = hero ? 1010 - 320 * eo((t - 0.1) / 0.9) + 320 * eo((t - 2.4) / 0.8) : 1010;
    const ok = hero && t > 1.15 && t < 3.6, open = hero ? eo((t - 1.3) / 0.7) * (1 - eo((t - 3.6) / 0.7)) : 0;
    let s = sky(hero ? 'skdh' : 'skdb', '#8fd3ff', '#eaf7ff') + cloud(560 + 12 * Math.sin(t * 0.5), 40, 0.6);
    s += `<rect x="0" y="120" width="876" height="480" fill="#ffd8a8"/><rect x="0" y="100" width="876" height="40" fill="#c0503f"/>`;
    s += win(60, 250, 170, 130) + `<rect x="0" y="600" width="876" height="136" fill="#c9ccd4"/>` + [0, 1, 2, 3, 4, 5, 6].map(i => `<line x1="${i * 140}" y1="600" x2="${i * 140 - 60}" y2="736" stroke="#aeb3bd" stroke-width="4"/>`).join('');
    // the room behind the doorway, and light falling outside when it opens
    s += `<defs><linearGradient id="${cid}g" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#fff3c4"/><stop offset="1" stop-color="#ffd27a"/></linearGradient><clipPath id="${cid}"><rect x="330" y="230" width="200" height="370"/></clipPath></defs>`;
    s += `<rect x="316" y="216" width="228" height="384" rx="6" fill="#ffffff"/><rect x="330" y="230" width="200" height="370" fill="url(#${cid}g)"/>`;
    s += `<line x1="430" y1="230" x2="430" y2="280" stroke="#7a4b00" stroke-width="4"/><path d="M405,300 Q430,272 455,300Z" fill="#FFB547"/><circle cx="430" cy="306" r="9" fill="#fff59d"/>`;
    s += `<rect x="350" y="470" width="70" height="130" rx="6" fill="#9b8cff"/><circle cx="480" cy="540" r="34" fill="#2fb36b"/><rect x="468" y="560" width="24" height="40" fill="#8b5a2b"/>`;
    if (open > 0.02) s += `<path d="M330,600 L530,600 L590,736 L270,736Z" fill="#fff3c4" opacity="${(0.55 * open).toFixed(2)}"/>`;
    // the door slides into the wall
    const dx = 330 - 196 * open;
    s += `<g clip-path="url(#${cid})"><rect x="${dx.toFixed(1)}" y="230" width="200" height="370" fill="#8d5a3b"/>` +
         `<rect x="${(dx + 26).toFixed(1)}" y="258" width="148" height="140" rx="10" fill="#7a4b2f"/><rect x="${(dx + 26).toFixed(1)}" y="420" width="148" height="150" rx="10" fill="#7a4b2f"/>` +
         `<circle cx="${(dx + 176).toFixed(1)}" cy="420" r="10" fill="#FFC93C"/></g>`;
    s += `<rect x="360" y="604" width="140" height="18" rx="8" fill="#5b6478"/>`;
    // card reader with its light
    const led = ok ? '#2fe07a' : hero && t > 3.6 ? '#ff5b5b' : '#3b4a6b';
    s += `<rect x="596" y="320" width="68" height="104" rx="14" fill="#14213d" stroke="#0e1530" stroke-width="4"/><circle cx="630" cy="342" r="9" fill="${led}"/>` +
         [0, 1, 2].map(k => `<path d="M${612 + k * 9},${372 - k * 6} q${12 + k * 4},${14 + k * 6} 0,${28 + k * 12}" stroke="#6EC8FF" stroke-width="4" fill="none" stroke-linecap="round" transform="rotate(-90 630 386)"/>`).join('');
    if (hero && t > 1.0 && t < 1.7) for (let k = 0; k < 2; k++) { const p = ((t - 1.0) * 1.6 + k * 0.5) % 1;
      s += `<circle cx="630" cy="380" r="${(50 + p * 50).toFixed(1)}" fill="none" stroke="#2fe07a" stroke-width="${(6 * (1 - p)).toFixed(1)}" opacity="${(1 - p).toFixed(2)}"/>`; }
    s += wire(630, 424, 760, 640) + board(800, 668, t, hero);
    if (hero) s += handCard(hx, 382);
    if (!hero) { s += pulse(630, 372, 46, t, '#FFB547'); s += lab(630, 262, 'قارئ البطاقات', '#FFB547'); }
    else { s += lab(640, 262, 'بطاقة صحيحة', '#2fe07a', ok ? eo((t - 1.15) / 0.4) : 0, 30);
           s += lab(430, 175, t < 3.5 ? 'الباب يُفتح' : 'ويُغلق وحده', '#FFB547', eo((t - 1.4) / 0.5), 30); }
    return s;
  };

  // ------------------------------------------------------------------ flood alarm: the water reaches the red line, the alarm sounds
  SC.flood = (t, st) => {
    const hero = st === 'hero';
    const WL = hero ? 590 - 128 * eo((t - 0.3) / 2.0) : 590, alarm = hero && WL <= 474, flash = alarm && Math.floor(t * 4) % 2 === 0;
    let s = hero ? sky('skfh', '#9fb2c6', '#e2e9f0') : sky('skfb', '#8fd3ff', '#eaf7ff');
    if (!hero) s += sun(760, 95, t, 46);
    s += cloud(80 + 12 * Math.sin(t * 0.6), 70, 0.9, hero ? '#8a9bb0' : '#ffffff') + cloud(420 + 10 * Math.sin(t * 0.5), 55, 1.0, hero ? '#7d8ea3' : '#ffffff') + (hero ? cloud(640, 85, 0.8, '#8a9bb0') : '');
    // water in the river channel, under the ground shape
    const wv = k => (6 * Math.sin(t * 4 + k)).toFixed(1);
    s += `<path d="M230,${WL} Q300,${WL - +wv(0)} 370,${WL} T510,${WL} T650,${WL} L650,690 L230,690Z" fill="#3fa9f5"/>`;
    s += `<path d="M0,420 L250,420 C300,420 300,640 360,640 L540,640 C600,640 600,420 650,420 L876,420 L876,736 L0,736Z" fill="#8fd17a"/>`;
    s += `<path d="M0,452 L240,452 C282,452 286,672 360,672 L540,672 C614,672 618,452 660,452 L876,452 L876,736 L0,736Z" fill="#74c463"/>`;
    // the house on the left bank
    s += `<rect x="60" y="330" width="150" height="90" fill="#fff4e0" stroke="#0b1530" stroke-width="4"/><path d="M48,334 L135,270 L222,334Z" fill="#c0503f"/>` +
         `<rect x="88" y="356" width="40" height="34" fill="${alarm ? '#fff59d' : '#9fd8ff'}" stroke="#0b1530" stroke-width="3"/><rect x="150" y="364" width="34" height="56" fill="#8d5a3b"/>`;
    // measuring pole with the red line and the sensor
    s += `<rect x="440" y="360" width="20" height="290" fill="#ffffff" stroke="#0b1530" stroke-width="3"/>`;
    for (let k = 0; k < 9; k++) s += `<rect x="440" y="${372 + k * 30}" width="${k % 2 ? 10 : 20}" height="5" fill="#0b1530"/>`;
    s += `<rect x="412" y="467" width="76" height="8" rx="4" fill="#ff3b3b"/><rect x="462" y="456" width="40" height="30" rx="8" fill="#14213d"/><circle cx="482" cy="471" r="7" fill="${alarm ? '#ff5b5b' : hero ? '#2EE6C5' : '#3b4a6b'}"/>`;
    // alarm tower on the right bank
    s += `<rect x="752" y="230" width="16" height="190" fill="#7b8399"/><rect x="726" y="196" width="68" height="44" rx="10" fill="#14213d"/>` +
         `<path d="M736,196 Q760,150 784,196Z" fill="${flash ? '#ff3b3b' : alarm ? '#ff9a9a' : '#c9d3e8'}"/>`;
    if (alarm) { s += `<circle cx="760" cy="180" r="${flash ? 46 : 30}" fill="#ff3b3b" opacity="0.25"/>`;
      for (let k = 0; k < 3; k++) { const p = (t * 1.5 + k / 3) % 1;
        s += `<path d="M${800 + p * 50},${190 - 10 - p * 14} q${14 + p * 10},${20 + p * 14} 0,${40 + p * 28}" stroke="#ff3b3b" stroke-width="5" fill="none" stroke-linecap="round" opacity="${(1 - p).toFixed(2)}"/>`; } }
    s += wire(482, 486, 600, 560, '#0e1530') + wire(600, 560, 760, 420, '#0e1530');
    // rain
    if (hero && t > 0.2) for (let k = 0; k < 44; k++) { const x = (k * 97 + 30) % 876, y = ((t * 900 + k * 53) % 560) - 40;
      s += `<line x1="${x}" y1="${y.toFixed(1)}" x2="${x - 6}" y2="${(y + 22).toFixed(1)}" stroke="#4a6a8a" stroke-width="4" stroke-linecap="round" opacity="0.55"/>`; }
    if (!hero) { s += pulse(482, 471, 30, t, '#FFB547'); s += lab(450, 310, 'مستشعر مستوى الماء', '#FFB547'); }
    else { if (!alarm) s += lab(450, 310, 'الماء يرتفع', '#6EC8FF', eo((t - 0.6) / 0.5), 30);
           else { s += lab(450, 310, 'إنذار مبكر!', '#ff5b5b', 1, 34); s += lab(160, 230, 'تحذير للجميع', '#FFB547', eo((t - 2.6) / 0.5), 30); } }
    return s;
  };

  // ------------------------------------------------------------------ delivery drone: take off, deliver the parcel, come back
  function drone(x, y, t, ang, parcel) {
    let s = `<g transform="translate(${x.toFixed(1)} ${y.toFixed(1)}) rotate(${ang.toFixed(1)})">`;
    if (parcel) s += `<line x1="-16" y1="16" x2="-12" y2="40" stroke="#0b1530" stroke-width="3"/><line x1="16" y1="16" x2="12" y2="40" stroke="#0b1530" stroke-width="3"/>` +
                     `<rect x="-30" y="40" width="60" height="50" rx="6" fill="#c98b4e" stroke="#7a4b2f" stroke-width="3"/><rect x="-30" y="58" width="60" height="9" fill="#e9b36a"/>`;
    s += `<rect x="-82" y="-14" width="164" height="10" rx="5" fill="#3b4a6b"/>`;
    [-75, 75].forEach(px => { const w = 40 + 8 * Math.sin(t * 60 + px);
      s += `<rect x="${px - 4}" y="-28" width="8" height="18" fill="#3b4a6b"/><ellipse cx="${px}" cy="-30" rx="${w.toFixed(1)}" ry="6" fill="#9fb2c6" opacity="0.65"/><rect x="${px - 30}" y="-32" width="60" height="4" rx="2" fill="#0b1530" opacity="0.8"/>`; });
    s += `<rect x="-46" y="-20" width="92" height="36" rx="16" fill="#14213d"/><rect x="-36" y="-12" width="72" height="8" rx="4" fill="#2EE6C5"/><circle cx="34" cy="8" r="7" fill="#6EC8FF"/>` +
         `<line x1="-30" y1="16" x2="-40" y2="34" stroke="#3b4a6b" stroke-width="5" stroke-linecap="round"/><line x1="30" y1="16" x2="40" y2="34" stroke="#3b4a6b" stroke-width="5" stroke-linecap="round"/></g>`;
    return s;
  }
  SC.drone = (t, st) => {
    const hero = st === 'hero';
    const BX = 150, BY = 500, TY = 230, HX = 560, DY = 470;
    let s = sky(hero ? 'skeh' : 'skeb', '#8fd3ff', '#eaf7ff') + cloud(60 + (t * 30) % 900, 90, 0.7) + cloud(470 + 12 * Math.sin(t * 0.5), 60, 0.8) + hills();
    s += `<rect x="0" y="590" width="876" height="146" fill="#74c463"/>`;
    // base pad and the blue house with its delivery spot
    s += `<ellipse cx="${BX}" cy="${BY + 92}" rx="86" ry="20" fill="#5b6478"/><text x="${BX}" y="${BY + 102}" text-anchor="middle" font-family="Grotesk" font-weight="700" font-size="30" fill="#fff">H</text>`;
    s += `<rect x="660" y="430" width="160" height="170" fill="#6EC8FF" stroke="#0b1530" stroke-width="4"/><path d="M646,434 L740,360 L834,434Z" fill="#1f6fd1"/><rect x="722" y="520" width="40" height="80" fill="#8d5a3b"/>` +
         `<rect x="682" y="460" width="40" height="36" fill="#fff59d" stroke="#0b1530" stroke-width="3"/><rect x="762" y="460" width="40" height="36" fill="#fff59d" stroke="#0b1530" stroke-width="3"/>`;
    s += `<path d="M${HX - 26},${592} L${HX + 26},${612} M${HX + 26},${592} L${HX - 26},${612}" stroke="#ff5b5b" stroke-width="8" stroke-linecap="round"/>`;
    // the planned route
    const route = `M${BX},${BY} L${BX},${TY} L${HX},${TY} L${HX},${DY}`;
    s += `<path d="${route}" stroke="#FFB547" stroke-width="6" fill="none" stroke-dasharray="16 14" stroke-dashoffset="${(-t * 50).toFixed(1)}" opacity="${hero ? 0.45 : 1}"/>`;
    [[BX, TY, 1], [HX, TY, 2], [HX, DY, 3]].forEach(([x, y, k]) => {
      s += `<circle cx="${x}" cy="${y}" r="20" fill="#FFB547" opacity="${hero ? 0.5 : 1}"/><text x="${x}" y="${y + 9}" text-anchor="middle" font-family="Grotesk" font-weight="700" font-size="26" fill="#0b1530" opacity="${hero ? 0.6 : 1}">${k}</text>`; });
    let x = BX, y = BY, ang = 0, parcel = true, drop = -1;
    if (hero) {
      const up = eo(t / 0.9), fly = eo((t - 0.9) / 1.4), down = eo((t - 2.3) / 0.6), rise = eo((t - 3.3) / 0.5), back = eo((t - 3.8) / 1.2);
      x = BX + (HX - BX) * fly - (HX - BX) * back; y = BY - (BY - TY) * up + (DY - TY) * down - (DY - TY) * rise;
      ang = t > 0.9 && t < 2.3 ? 8 * Math.sin(Math.PI * clamp((t - 0.9) / 1.4)) : t > 3.8 ? -8 * Math.sin(Math.PI * clamp((t - 3.8) / 1.2)) : 0;
      if (t > 2.9) { parcel = false; drop = clamp((t - 2.9) / 0.35); }
    }
    if (drop >= 0) { const py = DY + 40 + (575 - DY - 40) * drop * drop;
      s += `<rect x="${HX - 30}" y="${py.toFixed(1)}" width="60" height="50" rx="6" fill="#c98b4e" stroke="#7a4b2f" stroke-width="3"/><rect x="${HX - 30}" y="${(py + 18).toFixed(1)}" width="60" height="9" fill="#e9b36a"/>`; }
    s += drone(x, y, t, ang, parcel);
    if (!hero) { s += pulse(HX, TY, 24, t, '#FFB547'); s += lab(355, 128, 'مسار الرحلة', '#FFB547'); }
    else { if (t > 0.9 && t < 3.1) s += lab(355, 128, 'الطرد في الطريق', '#6EC8FF', eo((t - 0.9) / 0.5), 30);
           if (t >= 3.1) s += lab(355, 128, 'تمّ التوصيل!', '#2EE6C5', eo((t - 3.1) / 0.4), 34); }
    return s;
  };

  // ------------------------------------------------------------------ robot artist: repeat 5 times, forward and turn 144 degrees, draws a star
  function bot(x, y, ang) {
    return `<g transform="translate(${x.toFixed(1)} ${y.toFixed(1)}) rotate(${ang.toFixed(1)})">` +
      `<rect x="-26" y="-56" width="52" height="18" rx="8" fill="#23262e"/><rect x="-26" y="38" width="52" height="18" rx="8" fill="#23262e"/>` +
      `<circle r="46" fill="#4C97FF" stroke="#0b1530" stroke-width="4"/><circle r="32" fill="#6eb0ff"/>` +
      `<circle cx="26" cy="-15" r="10" fill="#fff"/><circle cx="26" cy="15" r="10" fill="#fff"/><circle cx="30" cy="-15" r="5" fill="#0b1530"/><circle cx="30" cy="15" r="5" fill="#0b1530"/>` +
      `<circle r="12" fill="#7048e8" stroke="#fff" stroke-width="4"/></g>`;
  }
  SC.draw = (t, st) => {
    const hero = st === 'hero', L = 400, X0 = 238, Y0 = 330;
    const pts = [[X0, Y0]]; let a = 0;
    for (let i = 0; i < 5; i++) { const p = pts[i]; pts.push([p[0] + L * Math.cos(a * Math.PI / 180), p[1] + L * Math.sin(a * Math.PI / 180)]); a += 144; }
    let s = `<rect width="876" height="736" fill="#e6c79c"/>` + [0, 1, 2, 3, 4, 5].map(i => `<line x1="0" y1="${60 + i * 130}" x2="876" y2="${40 + i * 130}" stroke="#d4b07e" stroke-width="5"/>`).join('');
    s += `<rect x="118" y="78" width="656" height="590" rx="10" fill="#000" opacity="0.12"/><rect x="108" y="66" width="656" height="590" rx="10" fill="#ffffff"/>`;
    for (let i = 1; i < 12; i++) s += `<line x1="${108 + i * 54.7}" y1="66" x2="${108 + i * 54.7}" y2="656" stroke="#e3e8f2" stroke-width="2"/>`;
    for (let i = 1; i < 11; i++) s += `<line x1="108" y1="${66 + i * 53.6}" x2="764" y2="${66 + i * 53.6}" stroke="#e3e8f2" stroke-width="2"/>`;
    let x = X0, y = Y0, ang = 0, seg = 0, done = false;
    if (hero) {
      const u = (t - 0.15) / 0.72; seg = Math.max(0, Math.min(4, Math.floor(u)));
      const f = u - seg, mv = clamp(f / 0.78), tr = clamp((f - 0.78) / 0.22);
      if (u >= 5) { done = true; seg = 5; x = pts[5][0]; y = pts[5][1]; ang = 720; }
      else if (u < 0) { x = X0; y = Y0; }
      else { const p = pts[seg], q = pts[seg + 1], k = mv * mv * (3 - 2 * mv); x = p[0] + (q[0] - p[0]) * k; y = p[1] + (q[1] - p[1]) * k; ang = 144 * seg + 144 * tr; }
      let line = `M${pts[0][0].toFixed(1)},${pts[0][1].toFixed(1)}`;
      for (let i = 1; i <= Math.min(seg, 5); i++) line += ` L${pts[i][0].toFixed(1)},${pts[i][1].toFixed(1)}`;
      if (!done && u >= 0) line += ` L${x.toFixed(1)},${y.toFixed(1)}`;
      if (done) s += `<path d="M${pts.slice(0, 5).map(p => p[0].toFixed(1) + ',' + p[1].toFixed(1)).join(' L')}Z" fill="#FFD54A" opacity="${(0.6 * eo((t - 3.8) / 0.5)).toFixed(2)}"/>`;
      s += `<path d="${line}" stroke="#7048e8" stroke-width="12" fill="none" stroke-linecap="round" stroke-linejoin="round"/>`;
    }
    s += bot(x, y, ang);
    if (!hero) { s += pulse(X0, Y0, 16, t, '#FFB547'); s += lab(438, 128, 'القلم في وسط الروبوت', '#FFB547'); }
    else if (!done) s += lab(438, 128, `تكرار ${Math.max(1, Math.min(5, seg + 1))} من 5`, '#4C97FF', eo((t - 0.1) / 0.4), 32);
    else s += lab(438, 128, 'نجمة كاملة!', '#2EE6C5', eo((t - 3.75) / 0.4), 36);
    return s;
  };

  window.SCENES = SC;
})();
