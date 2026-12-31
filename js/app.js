/* Sprint 1 screens: AM-01 to AM-08 and IP-01 to IP-04. Each story number is written above its code. */
{
const $ = (s, r = document) => r.querySelector(s), $$ = (s, r = document) => [...r.querySelectorAll(s)];
const app = $('#app'), modal = $('#modal'), M = Model, framed = self !== top;
const esc = s => String(s ?? '').replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
const go = h => { if (location.hash === '#' + h) render(); else location.hash = h; };
const fmt = d => new Date(d).toLocaleDateString('en-GB', { day: 'numeric', month: 'short', year: 'numeric' });
const km = v => v.toLocaleString('en', { maximumFractionDigits: v < 100 ? 1 : 0 });
let tt; const toast = m => { const t = $('#toast'); t.textContent = m; t.classList.add('on'); clearTimeout(tt); tt = setTimeout(() => t.classList.remove('on'), 3500); };
const PATH = {
  home: 'M3 11l9-8 9 8v10h-6v-6H9v6H3z',
  plus: 'M12 5v14M5 12h14',
  gear: 'M12 9a3 3 0 100 6 3 3 0 000-6zM12 2v4M12 18v4M2 12h4M18 12h4M5 5l3 3M16 16l3 3M19 5l-3 3M8 16l-3 3',
  user: 'M12 12a4 4 0 100-8 4 4 0 000 8zM4 21c0-5 4-7 8-7s8 2 8 7',
  users: 'M9 11a4 4 0 100-8 4 4 0 000 8zM2 21c0-5 3-7 7-7s7 2 7 7M16 4a4 4 0 010 7M18 14c3 1 4 3 4 7',
  list: 'M6 3h12v18H6zM9 8h6M9 12h6M9 16h4',
  out: 'M10 3H4v18h6M9 12h12M17 8l4 4-4 4',
  check: 'M4 12l6 6L20 6',
  menu: 'M3 6h18M3 12h18M3 18h18',
  chart: 'M4 20V10M10 20V4M16 20v-7M22 20H2'
};
const ic = n => `<svg class="icon" viewBox="0 0 24 24" aria-hidden="true"><path d="${PATH[n]}"/></svg>`;

/* ---------- shared pieces ---------- */
const tower = (x, h, w, f) => `<rect x="${x}" y="${330 - h}" width="${w}" height="${h}" fill="${f}"/>` + Array.from({ length: Math.floor(h / 22) }, (_, i) => `<path d="M${x + 5} ${340 - h + i * 22}h${w - 10}" stroke="#ffffff55" stroke-width="3"/>`).join('');
const minaret = x => `<path d="M${x} 330V178h16v152z" fill="#c4583f"/><path d="M${x - 3} 178h22v-7h-22zM${x - 3} 236h22v-6h-22z" fill="#e08a6c"/><path d="M${x} 171c0-16 16-16 16 0z" fill="#fff3e6"/><path d="M${x + 8} 158v-14" stroke="#fff3e6" stroke-width="2"/>`;
const dome = (x, y, r) => `<path d="M${x - r} ${y}c-${r * .35}-${r * 1.1} ${r * .7}-${r * 1.2} ${r}-${r * 1.6} ${r * .3} ${r * .4} ${r * 1.35} ${r * .5} ${r} ${r * 1.6}z" fill="#fff3e6"/><path d="M${x} ${y - r * 1.55}v-12" stroke="#fff3e6" stroke-width="2.5"/>`;
const art = `<svg viewBox="0 0 620 340" role="img" aria-label="Lahore skyline with a mosque, towers and a satellite">
<g stroke="#ffffff30" fill="none"><circle cx="310" cy="330" r="150"/><circle cx="310" cy="330" r="225"/><circle cx="310" cy="330" r="300"/></g>
${[[40,120,38,'#3f6fae'],[84,176,30,'#5d8fce'],[120,100,40,'#35619c'],[166,206,28,'#7fabdf'],[430,190,32,'#5d8fce'],[468,130,40,'#35619c'],[514,214,30,'#7fabdf'],[550,110,38,'#3f6fae']].map(a => tower(...a)).join('')}
<path d="M506 66L330 196h70z" fill="#ffffff1c"/><g transform="translate(506 54) rotate(-28)"><rect x="-12" y="-10" width="24" height="20" fill="#e8eef7"/><path d="M-58-8h40V8h-40zM18-8h40V8H18z" fill="#8fb7ea" stroke="#fff"/><path d="M0 10v12" stroke="#fff" stroke-width="3"/></g>
${minaret(182)}${minaret(422)}${dome(310, 240, 34)}${dome(250, 254, 23)}${dome(370, 254, 23)}
<path d="M206 330v-76h208v76z" fill="#c4583f"/><path d="M276 330v-96h68v96z" fill="#d9705a"/><path d="M291 330v-50q19-32 38 0v50z" fill="#16305a"/>${[222, 248, 356, 382].map(x => `<path d="M${x} 330v-34q9-16 18 0v34z" fill="#8f3527"/>`).join('')}
<path d="M0 330h620" stroke="#fff" stroke-width="3"/>${[20, 78, 160, 452, 540, 598].map(x => `<circle cx="${x}" cy="318" r="13" fill="#4d9a63"/>`).join('')}</svg>`;
const authPage = inner => `<main class="auth"><div class="art">${art}<h1>AI-Based Urban Expansion Prediction and Smart City Simulation System (Lahore Case Study)</h1></div><section class="card">${inner}</section></main>`;
const field = (id, label, type = 'text', val = '', extra = '') => `<label for="${id}">${label}<input id="${id}" type="${type}" value="${esc(val)}" ${extra}></label>`;
const STEPS = [['study', 'Study area and years'], ['images', 'Satellite image'], ['prepare', 'Prepare images']];
const steps = now => `<ol class="steps two">${STEPS.map(([h, t], i) => `<li ${h === now ? 'class="now"' : ''}>${i === 0 || Store.project() ? `<a href="#${h}" ${h === now ? 'aria-current="step"' : ''}><span class="no">Step ${i + 1} of 3: </span>${t}</a>` : `<span>${t}</span>`}</li>`).join('')}</ol>`;
const NAV = [['dashboard', 'home', 'Dashboard'], ['new', 'plus', 'New Analysis'], ['classes', 'list', 'Land-Cover Classes'], ['profile', 'gear', 'Profile']];
function shell(route, title, body) {
  const u = Store.user(), here = STEPS.some(s => s[0] === route) ? 'new' : route;
  const items = u.role === 'Admin' ? [...NAV, ['users', 'users', 'User Management']] : NAV; // AM-05: only admins see this link
  return `<div class="shell"><nav class="side" aria-label="Main"><div class="top"><span>Urban Expansion Lahore</span><button data-act="menu" aria-label="Open menu" aria-expanded="false">${ic('menu')}</button></div><div class="me">${ic('user')}<span>${esc(u.name)}</span></div>${items.map(([h, i, t]) => `<a href="#${h}" ${h === here ? 'aria-current="page"' : ''}>${ic(i)}${t}</a>`).join('')}<button class="out" data-act="logout">${ic('out')}Logout</button></nav>
  <main class="main"><header><h1>${title}</h1></header>${body}</main></div>`;
}
const polyOf = p => p.area === 'custom' ? p.poly : M.AREAS[p.area][1];
const areaName = p => p.area === 'custom' ? 'Custom boundary' : M.AREAS[p.area][0];
const touch = (p, o) => { Object.assign(p, o, { at: new Date().toISOString() }); Store.save(); };
let maps = [];
function lmap(id, poly) {
  const m = L.map(id, { minZoom: 9, maxZoom: 15, zoomSnap: .5 }); maps.push(m); m.fitBounds(L.latLngBounds(poly || M.LAHORE), { padding: [12, 12] });
  // plain land around the study grid, so the map has no empty edges
  const N = M.N, plain = M.raster(M.satellite(M.landCover(2015).map(() => M.VEG), { land: 1 })), big = document.createElement('canvas'); big.width = big.height = N * 5; const x = big.getContext('2d');
  for (let i = 0; i < 5; i++) for (let j = 0; j < 5; j++) { x.save(); x.translate(i * N, j * N); if (i % 2) { x.translate(N, 0); x.scale(-1, 1); } if (j % 2) { x.translate(0, N); x.scale(1, -1); } x.drawImage(plain, 0, 0); x.restore(); }
  const [[S0, W0], [N0, E0]] = M.BOUNDS, dy = N0 - S0, dx = E0 - W0; L.imageOverlay(big.toDataURL(), [[S0 - 2 * dy, W0 - 2 * dx], [N0 + 2 * dy, E0 + 2 * dx]]).addTo(m);
  const base = L.imageOverlay(M.raster(M.satellite(M.landCover(2025))).toDataURL(), M.BOUNDS, { attribution: 'Generated sample imagery' }).addTo(m);
  if (!framed) L.control.layers({ 'Sample imagery': base, 'Street map (internet)': L.tileLayer('https://tile.openstreetmap.org/{z}/{x}/{y}.png', { maxZoom: 19, attribution: '&copy; OpenStreetMap contributors' }) }, null, { position: 'bottomleft' }).addTo(m);
  return m;
}
function openModal(html) { modal.innerHTML = `<div class="card stack" role="dialog" aria-modal="true">${html}</div>`; modal.hidden = false; $('input,button', modal)?.focus(); }
const closeModal = () => { modal.hidden = true; modal.innerHTML = ''; };
function exportFile(name, text, type) {
  openModal(`<h2>${esc(name)}</h2><pre tabindex="0">${esc(text)}</pre><div class="row">${framed ? '' : '<button class="btn" id="dl">Download</button>'}<button class="btn ${framed ? '' : 'alt'}" id="cp">Copy</button><button class="btn alt" data-act="close">Close</button></div>`);
  if ($('#dl')) $('#dl').onclick = () => { const a = document.createElement('a'); a.href = URL.createObjectURL(new Blob([text], { type })); a.download = name; a.click(); setTimeout(() => URL.revokeObjectURL(a.href), 2000); };
  $('#cp').onclick = () => navigator.clipboard.writeText(text).then(() => toast('Copied'), () => toast('Copy was blocked. Select the text instead.'));
}
const EMAIL = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
const weak = p => p.length < 8 || !/[A-Z]/.test(p) || !/[a-z]/.test(p) || !/\d/.test(p) || !/[^A-Za-z0-9]/.test(p);
const WEAK = 'Use at least 8 characters with a capital letter, a small letter, a number and a symbol.';
const bad = m => { $('.err').textContent = m; return false; };
function login(u) { Store.db.session = u.id; Store.db.current = null; Store.save(); go('dashboard'); }
const mine = () => Store.db.projects.filter(p => p.owner === Store.db.session).sort((a, b) => b.at.localeCompare(a.at));
let resetFor = null;
const resetLink = () => new URLSearchParams(location.search); // AM-04: uid and token from the email link

/* ---------- screens ---------- */
const CLASSES = [ // LC-01: the same list is in the database (landcover/migrations/0002_add_classes.py)
  { name: 'Built-up', colour: '#D32F2F', description: 'Houses, shops, factories and other buildings' },
  { name: 'Vegetation', colour: '#2E7D32', description: 'Farm land, parks, trees and grass' },
  { name: 'Roads', colour: '#616161', description: 'Main roads, streets and parking areas' },
  { name: 'Other', colour: '#C2A878', description: 'Open soil, water and all remaining land' }
];
const PAGES = {
  // AM-01: create an account
  signup: { open: 1, html: () => authPage(`<form class="stack" novalidate><h1>Create Account</h1>${field('nm', 'Name', 'text', '', 'autocomplete="name"')}${field('em', 'Email address', 'email', '', 'autocomplete="email"')}${field('pw', 'Password', 'password', '', 'autocomplete="new-password"')}${field('p2', 'Confirm password', 'password', '', 'autocomplete="new-password"')}<p class="err" role="alert"></p><button class="btn wide">Sign Up</button><p class="mute">Already have an account? <a href="#signin">Sign In</a></p><p class="mute">Demo only: use a made-up password, not a real one.</p></form>`),
    async submit() {
      const name = $('#nm').value.trim(), email = $('#em').value.trim().toLowerCase(), pw = $('#pw').value;
      if (!name) return bad('Enter your name.'); if (!EMAIL.test(email)) return bad('Enter a valid email address.');
      if (weak(pw)) return bad(WEAK); if (pw !== $('#p2').value) return bad('The two passwords do not match.');
      const d = await api('signup/', { name, email, password: pw });
      if (d?.error) return bad(d.error);
      if (d) { toast('Account created. Sign in to continue.'); return go('signin'); }
      if (Store.db.users.some(u => u.email === email)) return bad('An account with this email already exists.');
      if (weak(pw)) return bad(WEAK); if (pw !== $('#p2').value) return bad('The two passwords do not match.');
      Store.db.users.push({ id: Store.id(), name, email, role: 'Standard', active: true, org: '', pass: Store.hashDemo(pw) }); Store.save(); toast('Account created. Sign in to continue.'); go('signin');
    } },  // AM-02: log in
  signin: { open: 1, html: () => authPage(`<form class="stack" novalidate><h1>Sign In</h1>${field('em', 'Email address', 'email', '', 'autocomplete="username"')}${field('pw', 'Password', 'password', '', 'autocomplete="current-password"')}<p class="err" role="alert"></p><a href="#forgot">Forgot password?</a><button class="btn wide">Sign In</button><p class="mute">Don't have an account? <a href="#signup">Sign Up</a></p><hr style="width:100%;border:0;border-top:1px solid var(--line)"><p class="mute">Demo shortcuts</p><div class="g g2" style="margin:0"><button type="button" class="btn alt" data-act="demo" data-id="1">Enter as user</button><button type="button" class="btn alt" data-act="demo" data-id="2">Enter as admin</button></div></form>`),
    async submit() {
      const d = await api('login/', { email: $('#em').value, password: $('#pw').value });
      if (d?.error) return bad(d.error);
      if (d) return login(Store.fromServer(d));
      const u = Store.db.users.find(x => x.email === $('#em').value.trim().toLowerCase());
      if (!u || u.pass !== Store.hashDemo($('#pw').value)) return bad('The email or password is incorrect.');
      if (!u.active) return bad('This account is deactivated. Contact the administrator.'); login(u);
    } },  // AM-04: reset password
  forgot: { open: 1, html: () => authPage(`<form class="stack" novalidate><h1>Forgot Password?</h1><p>Enter your email address to reset your password.</p>${field('em', 'Email address', 'email')}<p class="err" role="alert"></p><div class="row between"><a href="#signin">Cancel</a><button class="btn">Send Reset Link</button></div><div id="sent"></div></form>`),
    async submit() {
      const e = $('#em').value.trim().toLowerCase(); if (!EMAIL.test(e)) return bad('Enter a valid email address.'); bad('');
      const d = await api('password-reset/', { email: e });
      if (d?.error) return bad(d.error);
      if (d) return $('#sent').innerHTML = `<p class="note">${d.message}</p>`;
      resetFor = Store.db.users.find(u => u.email === e) || null;
      $('#sent').innerHTML = `<p class="note">If this email is registered, a reset link is on its way.${resetFor ? ' No email is sent in the demo. <a href="#reset">Open the reset link here</a>.' : ''}</p>`;
    } },  reset: { open: 1, html: () => authPage(resetFor || resetLink().get('token') ? `<form class="stack" novalidate><h1>New Password</h1>${field('pw', 'New password', 'password', '', 'autocomplete="new-password"')}${field('p2', 'Confirm new password', 'password', '', 'autocomplete="new-password"')}<p class="err" role="alert"></p><button class="btn wide">Save Password</button></form>` : `<div class="stack"><h1>Link expired</h1><p>Ask for a new reset link.</p><a class="btn" href="#forgot">Reset password</a></div>`),
    async submit() { const p = $('#pw').value; if (weak(p)) return bad(WEAK); if (p !== $('#p2').value) return bad('The two passwords do not match.');
      const q = resetLink();
      if (q.get('token')) {
        const d = await api('password-reset/confirm/', { uid: q.get('uid'), token: q.get('token'), password: p });
        if (d?.error) return bad(d.error);
        history.replaceState(null, '', '/#signin'); render(); return toast('Password changed. Sign in with the new one.');
      }
      resetFor.pass = Store.hashDemo(p); Store.save(); resetFor = null; toast('Password changed. Sign in with the new one.'); go('signin'); } },

  // AM-08: dashboard with recent analyses and a New Analysis button
  dashboard: { title: () => `Welcome, ${esc(Store.user().name)}!`, html() {
    const p = mine(), up = p.filter(x => x.upload).length, card = (t, n, i) => `<div class="card stat"><div>${t}<b>${n}</b></div>${ic(i)}</div>`;
    const rows = p.map(x => `<tr><td data-l="Project name">${esc(x.name)}</td><td data-l="Study area">${areaName(x)}</td><td data-l="Years">${x.y0} and ${x.y1}</td><td data-l="Modified">${fmt(x.at)}</td><td data-l="Image"><span class="tag ${x.upload ? '' : 'wait'}">${x.upload ? 'Uploaded' : 'Not uploaded'}</span></td><td><button class="link" data-act="open" data-id="${x.id}">Open</button></td></tr>`).join('');
    return `<div class="g g3">${card('Saved analyses', p.length, 'list')}${card('With image', up, 'check')}${card('Without image', p.length - up, 'chart')}</div>
    <section class="card stack"><div class="row between"><h2>Recent Analyses</h2><a class="btn" href="#new">${ic('plus')}New Analysis</a></div>${p.length ? `<div class="scroll"><table class="cards"><thead><tr><th>Project name</th><th>Study area</th><th>Years</th><th>Modified</th><th>Image</th><th>Action</th></tr></thead><tbody>${rows}</tbody></table></div>` : '<p class="note">No analyses yet. Start a new one.</p>'}</section>`; },
    async after() {
      const d = await api('studies/');
      if (d?.studies && Store.setStudies(d.studies)) render();
    } },

  // IP-01: choose a Lahore zone.  IP-02: draw a boundary.  IP-03: choose the years
  study: { title: () => 'Study Area Selection', html() {
    const p = Store.project() || {}, ys = Array.from({ length: 11 }, (_, i) => 2015 + i), op = s => ys.map(y => `<option ${y === s ? 'selected' : ''}>${y}</option>`).join('');
    return steps('study') + `<div class="card g split"><div class="stack"><div class="row"><button class="btn alt" id="draw" aria-pressed="false">Draw custom boundary</button><button class="btn alt" id="undo" hidden>Undo point</button><button class="btn" id="fin" hidden>Finish boundary</button><span class="mute" id="hint">Pick a zone from the list, or draw your own.</span></div><div id="map" class="map"></div><details id="gj" hidden><summary>Boundary coordinates (GeoJSON)</summary><pre id="gjt"></pre><button class="btn alt" type="button" id="gjd">Download GeoJSON</button></details></div>
    <form class="stack" novalidate><h2>Analysis Configuration</h2>${field('nm', 'Project name', 'text', p.name || 'Lahore_Study_' + (mine().length + 1), 'maxlength="50"')}${field('ct', 'City', 'text', 'Lahore', 'readonly')}
    <label for="ar">Study area<select id="ar">${Object.entries(M.AREAS).map(([k, v]) => `<option value="${k}" ${p.area === k ? 'selected' : ''}>${v[0]}</option>`).join('')}<option value="custom" ${p.area === 'custom' ? 'selected' : ''}>Custom boundary</option></select></label>
    <label for="y0">First year<select id="y0">${op(p.y0 || 2015)}</select></label><label for="y1">Second year<select id="y1">${op(p.y1 || 2025)}</select></label><p id="size" class="note"></p><p class="err" role="alert"></p><button class="btn wide">Save &amp; Continue</button></form></div>`; },
    after() {
      // IP-03: fill both lists with the years that the database has
      api('years/').then(d => { if (!d?.years) return; ['#y0', '#y1'].forEach(k => { const e = $(k); if (!e) return; const v = e.value; e.innerHTML = d.years.map(y => `<option>${y}</option>`).join(''); if (d.years.includes(+v)) e.value = v; }); });
      const p = Store.project(), m = lmap('map'); let poly = p?.area === 'custom' ? p.poly : null, pts = [], drawing = false, shape, line = L.polyline([], { color: '#ffd54a', weight: 3 }).addTo(m);
      const dots = L.layerGroup().addTo(m), cur = () => $('#ar').value === 'custom' ? poly : M.AREAS[$('#ar').value][1];
      const show = () => { shape?.remove(); const q = cur(); if (q) { shape = L.polygon(q, { color: '#fff', weight: 3, fillColor: '#9cc3ff', fillOpacity: .25 }).addTo(m); m.fitBounds(shape.getBounds(), { padding: [16, 16] }); $('#size').textContent = `Selected area: about ${km(M.maskOf(q).reduce((a, b) => a + b, 0) * M.CELL)} sq km inside Lahore's demo grid`; } else $('#size').textContent = 'No boundary drawn yet.'; const own = $('#ar').value === 'custom' && q; $('#gj').hidden = !own; if (own) $('#gjt').textContent = JSON.stringify(Geo.toGeoJSON(q, $('#nm').value), null, 1); };
      $('#gjd').onclick = () => exportFile('boundary.geojson', JSON.stringify(Geo.toGeoJSON(poly, $('#nm').value), null, 1), 'application/geo+json');
      const redraw = () => { line.setLatLngs(pts); dots.clearLayers(); pts.forEach(a => L.circleMarker(a, { radius: 5, color: '#ffd54a', fillOpacity: 1 }).addTo(dots)); $('#hint').textContent = pts.length < 3 ? `Click the map to add points (${pts.length} of at least 3).` : `${pts.length} points. Finish when the shape is ready.`; };
      const mode = on => { drawing = on; $('#draw').setAttribute('aria-pressed', on); $('#undo').hidden = $('#fin').hidden = !on; if (on) { $('#gj').hidden = true; pts = []; shape?.remove(); redraw(); } else { line.setLatLngs([]); dots.clearLayers(); $('#hint').textContent = 'Pick a zone from the list, or draw your own.'; } };
      $('#draw').onclick = () => { mode(!drawing); if (drawing) $('#ar').value = 'custom'; else show(); };
      $('#undo').onclick = () => { pts.pop(); redraw(); };
      $('#fin').onclick = () => { if (pts.length < 3) return toast('Add at least 3 points.'); if (M.maskOf(pts).reduce((a, b) => a + b, 0) < 60) return toast('This area is too small. Draw a bigger one inside Lahore.'); poly = pts; mode(false); $('#ar').value = 'custom'; show(); };
      m.on('click', e => { if (drawing) { pts.push([+e.latlng.lat.toFixed(5), +e.latlng.lng.toFixed(5)]); redraw(); } });
      $('#ar').onchange = () => { if ($('#ar').value === 'custom' && !poly) mode(true); else { mode(false); show(); } }; show();
      this.submit = async () => {
        const name = $('#nm').value.trim(), y0 = +$('#y0').value, y1 = +$('#y1').value;
        if (!name) return bad('Enter a project name.'); if (!cur() || drawing) return bad('Finish the boundary on the map first.'); if (y1 <= y0) return bad('The second year must be later than the first year.');
        const chk = await api(`years/check/?first=${y0}&second=${y1}`); if (chk?.error) return bad(chk.error); // IP-03: the server checks the years too
        const o = { name, area: $('#ar').value, poly: $('#ar').value === 'custom' ? poly : null, geojson: $('#ar').value === 'custom' ? Geo.toGeoJSON(poly, name) : null, y0, y1 }; let q = Store.project();
        const d = await api('studies/save/', { id: q?.server, name, area: o.area, boundary: o.geojson, first_year: y0, second_year: y1 }); // IP-01, IP-02
        if (d?.error) return bad(d.error);
        if (!q) { q = { id: Store.id(), owner: Store.db.session, upload: null }; Store.db.projects.push(q); Store.db.current = q.id; }
        if (d) { q.server = d.id; q.id = Store.db.current = 100000 + d.id; }
        touch(q, o); go('images');
      };
    } },

  // IP-04: upload a GeoTIFF image
  images: { need: 1, title: () => 'Satellite Image Upload', html() {
    const p = Store.project();
    return steps('images') + `<div class="card g splitl"><div class="stack"><h2>${esc(p.name)}</h2><p>Study area: ${areaName(p)}<br>Years: ${p.y0} and ${p.y1}</p><label for="file">Upload GeoTIFF (optional)<input type="file" id="file" accept=".tif,.tiff"></label><label for="iy">Year of the image<select id="iy"><option>${p.y0}</option><option>${p.y1}</option></select></label><p id="fmsg" class="mute" role="status">Choose a GeoTIFF image of Lahore with blue, green, red, nir and swir bands, up to 100 MB.</p><a class="btn" href="#prepare">Next</a></div>
    <div><p class="note" id="none">No image uploaded yet.</p><section id="up" class="stack" hidden><h2>Uploaded image</h2><p id="upt"></p><div id="map" class="map small"></div><p class="mute">The white line is your study area.</p><div><button class="btn alt" id="upx">Remove image</button></div></section></div></div>
    <section class="card stack" id="il" hidden><h2>Images of this analysis</h2><div class="scroll"><table class="cards"><thead><tr><th>File</th><th>Year</th><th>Size</th><th>Actions</th></tr></thead><tbody id="ib"></tbody></table></div></section>`; },
    after() {
      const p = Store.project();
      let um; const url = `studies/${p.server}/image/`;
      const showUp = async () => {
        if (p.upload?.remote) { // the image is on the server, this browser does not have the preview yet
          const r = await fetch('/api/' + url + 'open/'); if (!r.ok || !$('#up')) return;
          try { touch(p, { upload: await Geo.readTiff(new File([await r.blob()], 'satellite.tif')) }); } catch (err) { return msg('The saved image ' + err.message, true); }
        }
        const u = p.upload; $('#up').hidden = !u; $('#none').hidden = !!u; um?.remove(); maps = maps.filter(x => x !== um); um = null; if (!u) return;
        $('#upt').textContent = `${u.name}: ${u.width} × ${u.height} pixels, ${u.bands} band${u.bands > 1 ? 's' : ''}, ${u.mb} MB`;
        um = lmap('map'); L.imageOverlay(u.img, u.bounds).addTo(um); L.polygon(polyOf(p), { color: '#fff', weight: 3, fill: false }).addTo(um); um.fitBounds(u.bounds);
      };
      const msg = (t, bad) => { $('#fmsg').textContent = t; $('#fmsg').className = bad ? 'err' : 'mute'; };
      // IP-07: list the images.  IP-05: show the details of one image
      let images = [];
      const list = async () => {
        const d = p.server ? await api(`studies/${p.server}/images/`) : null; if (!d?.images || !$('#il')) return;
        images = d.images; $('#il').hidden = !images.length;
        $('#ib').innerHTML = images.map(i => `<tr><td data-l="File">${esc(i.name)}</td><td data-l="Year">${i.year || 'Not available'}</td><td data-l="Size">${i.size_mb} MB</td><td><button class="link" data-info="${i.id}">Details</button> <button class="link red" data-del="${i.id}">Remove</button></td></tr>`).join('');
      };
      const afterRemove = async () => { msg('Image removed.'); $('#file').value = ''; await list(); touch(p, { upload: images.length ? { remote: true } : null }); showUp(); };
      $('#ib').onclick = e => {
        const b = e.target.closest('button'); if (!b) return; const i = images.find(x => x.id === +(b.dataset.info || b.dataset.del));
        if (b.dataset.info) {
          const no = 'Not available', wrong = i.taken_on && i.year && +i.taken_on.slice(0, 4) !== i.year;
          return openModal(`<h2>Image details</h2><p style="overflow-wrap:anywhere">${esc(i.name)}</p><p>Year: <b>${i.year || no}</b><br>Date: <b>${i.taken_on ? fmt(i.taken_on + 'T00:00') : no}</b><br>Source: <b>${esc(i.source || no)}</b><br>Uploaded: <b>${fmt(i.uploaded_at)}</b></p>${wrong ? '<p class="err">The date does not match the chosen year. Please check the image.</p>' : ''}<button class="btn" data-act="close">Close</button>`);
        }
        openModal(`<h2>Remove this image?</h2><p style="overflow-wrap:anywhere">${esc(i.name)}</p><p>The file will be deleted from the server.</p><div class="row"><button class="btn" id="yes">Remove</button><button class="btn alt" data-act="close">Cancel</button></div>`);
        $('#yes').onclick = async () => { const d = await api(`images/${i.id}/remove/`, {}); closeModal(); if (d?.error) return msg(d.error, true); afterRemove(); };
      };
      list();
      $('#file').onchange = async e => {
        const f = e.target.files[0]; if (!f) return; msg('Reading ' + f.name + '…');
        try { const u = await Geo.readTiff(f);
          if (p.server) { const form = new FormData(); form.append('image', f); form.append('year', $('#iy').value); const d = await api(url, form); if (d?.error) return msg(d.error, true); }
          if (!$('#up')) return; touch(p, { upload: u }); msg(f.name + ' was uploaded and saved with this project.'); showUp(); list(); }
        catch (err) { if ($('#fmsg')) { msg(f.name + ' ' + err.message, true); e.target.value = ''; } }
      };
      $('#upx').onclick = async () => { if (p.server) { const d = await api(url + 'remove/', {}); if (d?.error) return msg(d.error, true); return afterRemove(); } touch(p, { upload: null }); $('#file').value = ''; msg('Image removed.'); showUp(); }; showUp();
    } },

  // IP-08: prepare the images.  IP-13: show them on the map.  IP-14: save the dataset
  prepare: { need: 1, title: () => 'Prepare Images', html() {
    const p = Store.project();
    return steps('prepare') + `<div class="card g splitl"><div class="stack"><h2>${esc(p.name)}</h2><p id="pi">${p.server ? 'Loading…' : 'This step needs the server. Log in with your own account.'}</p><button class="btn" id="run" disabled>Prepare Images</button><p id="pmsg" class="mute" role="status"></p><ol id="ps" class="stack" style="padding-left:20px"></ol><button class="btn alt" id="sv" disabled>Save Dataset</button><p id="sat" class="mute"></p><a class="btn alt" href="#dashboard">Finish</a></div>
    <div><p class="note" id="pn">The prepared images will be shown here.</p><section id="pv" class="stack" hidden><div class="g g2" style="margin:0"><label for="py">Year<select id="py"><option>${p.y0}</option><option>${p.y1}</option></select></label><label for="pl">Layer<select id="pl"><option value="natural">Natural colours</option><option value="ndvi">Plants (NDVI)</option><option value="ndbi">Buildings (NDBI)</option><option value="ndwi">Water (NDWI)</option></select></label></div><div id="map" class="map"></div><p class="mute">Empty places are clouds or have no data.</p></section></div></div>`; },
    async after() {
      const p = Store.project(); if (!p.server) return; const url = `studies/${p.server}/`;
      const msg = (t, bad) => { if (!$('#pmsg')) return; $('#pmsg').textContent = t; $('#pmsg').className = bad ? 'err' : 'mute'; };
      let pm, over;
      const show = async () => { // IP-13
        $('#pv').hidden = false; $('#pn').hidden = true;
        const d = await api(`${url}prepared/${$('#py').value}/${$('#pl').value}/`); if (!$('#pv')) return; if (!d || d.error) return msg(d?.error || 'The picture could not be loaded.', true);
        if (!pm) { pm = lmap('map', d.bounds); L.polygon(polyOf(p), { color: '#fff', weight: 2, fill: false }).addTo(pm); }
        over?.remove(); over = L.imageOverlay(d.picture, d.bounds).addTo(pm);
      };
      const state = async () => {
        const d = await api(url + 'prepare/'); if (!$('#pi')) return; if (!d || d.error) return msg(d?.error || 'Log in again.', true);
        $('#pi').innerHTML = d.images.map(i => `${i.year}: ${i.name ? esc(i.name) : '<b>no image yet</b>'}`).join('<br>');
        $('#run').disabled = false; $('#sv').disabled = !d.prepared; $('#sat').textContent = d.saved_at ? 'Saved on ' + fmt(d.saved_at) : ''; return d;
      };
      $('#run').onclick = async () => { // IP-08
        $('#run').disabled = true; $('#ps').innerHTML = ''; msg('Preparing the images. This can take a minute…');
        const d = await api(url + 'prepare/run/', {}); if (!$('#run')) return; $('#run').disabled = false;
        if (!d || d.error) return msg(d?.error || 'Log in again.', true);
        $('#ps').innerHTML = d.steps.map(s => `<li><b>${esc(s.name)}</b> <span class="tag ${s.done ? '' : 'off'}">${s.done ? 'Done' : 'Failed'}</span>${s.note ? `<br><span class="mute" style="overflow-wrap:anywhere">${esc(s.note)}</span>` : ''}</li>`).join('');
        $('#run').textContent = d.status === 'Failed' ? 'Try Again' : 'Prepare Images';
        msg(d.status === 'Failed' ? 'Status: Failed' : 'Status: Completed', d.status === 'Failed'); await state(); if (d.status !== 'Failed' && $('#pv')) show();
      };
      $('#sv').onclick = async () => { const d = await api(url + 'dataset/save/', {}); if (!d || d.error) return msg(d?.error || 'Log in again.', true); toast('Dataset saved'); state(); }; // IP-14
      $('#py').onchange = $('#pl').onchange = show;
      const d = await state(); if (d?.prepared && $('#pv')) show();
    } },

  // LC-01: show the land-cover classes
  classes: { title: () => 'Land-Cover Classes', html: () => `<section class="card stack"><p>Each colour on the classified map stands for one type of land.</p><div class="scroll"><table><thead><tr><th>Colour</th><th>Class</th><th>Description</th></tr></thead><tbody id="cl"><tr><td colspan="3">Loading…</td></tr></tbody></table></div></section>`,
    async after() {
      const d = await api('classes/'); if (!$('#cl')) return;
      const list = d?.classes || (d ? [] : CLASSES); // no server: show the standard list
      $('#cl').innerHTML = list.map(c => `<tr><td><span style="display:inline-block;width:28px;height:28px;border:1px solid #0003;background:${esc(c.colour)}"></span></td><td>${esc(c.name)}</td><td>${esc(c.description)}</td></tr>`).join('') || `<tr><td colspan="3">${esc(d.error || 'No classes set.')}</td></tr>`;
    } },

  // AM-07: view and update the profile (saved in SQLite through /api/profile/)
  profile: { title: () => 'Profile', html() { const u = Store.user(); return `<form class="card stack" novalidate style="max-width:760px"><h2>Personal Information</h2>${field('nm', 'Full name', 'text', u.name)}${field('em', 'Email address', 'email', u.email, 'readonly')}${field('og', 'Affiliation', 'text', u.org)}<p>Role: ${u.role}</p><p class="err" role="alert"></p><div><button class="btn">Save Changes</button></div></form>`; },
    async after() {
      const d = await api('profile/'); if (!d || d.error || !$('#og')) return;
      $('#nm').value = d.name; $('#em').value = d.email; $('#og').value = d.affiliation;
    },
    async submit() {
      const u = Store.user(), name = $('#nm').value.trim(), affiliation = $('#og').value.trim(); if (!name) return bad('Enter your name.');
      const d = await api('profile/', { name, affiliation }); if (d?.error) return bad(d.error);
      u.name = name; u.org = affiliation; Store.save(); render(); toast(d ? 'Changes saved in the database' : 'Changes saved in this browser');
    } },

  // AM-06: admin sees all users and turns accounts on or off
  users: { admin: 1, title: () => 'User Management', html: () => `<section class="card stack">${field('q', 'Search users', 'search')}<div class="scroll"><table class="cards"><thead><tr><th>ID</th><th>Name</th><th>Email</th><th>Role</th><th>Status</th><th>Actions</th></tr></thead><tbody id="ub"></tbody></table></div></section>`,
    after() { let users = Store.db.users; const f = () => { const q = $('#q').value.toLowerCase(); $('#ub').innerHTML = users.filter(u => (u.name + u.email).toLowerCase().includes(q)).map(u => `<tr><td data-l="ID">${u.id}</td><td data-l="Name">${esc(u.name)}</td><td data-l="Email">${esc(u.email)}</td><td data-l="Role">${u.role}</td><td data-l="Status"><span class="tag ${u.active ? '' : 'off'}">${u.active ? 'Active' : 'Inactive'}</span></td><td>${(u.me ?? u.id === Store.db.session) ? '<span class="mute">You</span>' : `<button class="link ${u.active ? 'red' : ''}" data-act="toggle" data-id="${u.id}">${u.active ? 'Deactivate' : 'Activate'}</button>`}</td></tr>`).join('') || '<tr><td colspan="6">No user matches this search.</td></tr>'; }; $('#q').oninput = f; f(); api('users/').then(d => { if (d?.users && $('#ub')) { users = d.users; f(); } }); } }
};

/* ---------- actions shared by several screens ---------- */
const ACT = {
  async logout() { await api('logout/', {}); Store.db.session = Store.db.current = null; Store.save(); go('signin'); }, // AM-03
  demo: id => { const u = Store.db.users.find(u => u.id === id); if (!u.active) return bad('This demo account was deactivated.'); login(u); },
  close: closeModal,
  menu() { const o = $('.side').classList.toggle('open'); $('.top button').setAttribute('aria-expanded', o); },
  open: id => { Store.db.current = id; Store.save(); go('study'); },
  async toggle(id) {
    const d = await api(`users/${id}/toggle/`, {});
    if (d?.error) return toast(d.error);
    if (d) { render(); return toast(d.message); }
    const u = Store.db.users.find(x => x.id === id); u.active = !u.active; Store.save(); render(); toast(`${u.name} is now ${u.active ? 'active' : 'inactive'}`);
  } // AM-06
};
document.addEventListener('click', e => { const b = e.target.closest('[data-act]'); if (b) ACT[b.dataset.act](+b.dataset.id); });
document.addEventListener('keydown', e => { if (e.key === 'Escape' && !modal.hidden) closeModal(); });
let page;
app.addEventListener('submit', e => { e.preventDefault(); page.submit?.(); });

function render() {
  maps.forEach(m => m.remove()); maps = []; closeModal();
  let h = location.hash.slice(1) || 'signin'; const u = Store.user();
  if (h === 'new') { Store.db.current = null; Store.save(); history.replaceState(null, '', '#study'); h = 'study'; }
  page = PAGES[h] || PAGES[h = u ? 'dashboard' : 'signin'];
  if (!u && !page.open) page = PAGES[h = 'signin']; // sign in first
  if (u && page.open) page = PAGES[h = 'dashboard'];
  if (page.need && !Store.project()) page = PAGES[h = 'dashboard'];
  if (page.admin && u.role !== 'Admin') { // role-based access (AM-05)
    app.innerHTML = shell(h, 'Access denied', '<section class="card stack" style="max-width:560px"><p>Only a system administrator can open this page.</p><div><a class="btn" href="#dashboard">Back to dashboard</a></div></section>'); return;
  }
  app.innerHTML = page.open ? page.html() : shell(h, page.title(), page.html()); page.after?.(); scrollTo(0, 0);
}
addEventListener('hashchange', render); render();
}
