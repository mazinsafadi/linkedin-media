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

  window.SCENES = SC;
})();
