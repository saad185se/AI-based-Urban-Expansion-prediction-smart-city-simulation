/* Demo storage. Everything is kept in this browser only.
   Replace each function with a fetch() to the Django REST API when the backend is ready.
   Real password hashing must happen in Django: hashDemo is NOT secure. */
const Store = (() => {
  const KEY = 'urban-sprint1-v1';
  const hashDemo = s => { let h = 5381; for (const c of s) h = (Math.imul(h, 33) ^ c.charCodeAt(0)) >>> 0; return h.toString(16); };
  const day = n => new Date(Date.now() - n * 864e5).toISOString();
  const seed = () => ({
    users: [
      { id: 1, name: 'Ahsan', email: 'user@demo.pk', role: 'Standard', active: true, org: 'UMT Lahore', pass: hashDemo('Demo@1234') },
      { id: 2, name: 'System Admin', email: 'admin@demo.pk', role: 'Admin', active: true, org: 'UMT Lahore', pass: hashDemo('Admin@1234') },
      { id: 3, name: 'Sample Planner', email: 'planner@demo.pk', role: 'Standard', active: true, org: 'City planning', pass: hashDemo('Demo@1234') },
      { id: 4, name: 'Sample Student', email: 'student@demo.pk', role: 'Standard', active: false, org: 'UMT Lahore', pass: hashDemo('Demo@1234') }
    ],
    projects: [
      { id: 1, owner: 1, name: 'Lahore_2025_Growth', area: 'full', poly: null, geojson: null, y0: 2015, y1: 2025, upload: null, at: day(1) },
      { id: 2, owner: 1, name: 'South_Zone_Study', area: 'south', poly: null, geojson: null, y0: 2018, y1: 2025, upload: null, at: day(4) }
    ],
    session: null, current: null, next: 10
  });
  let db; try { db = JSON.parse(localStorage.getItem(KEY)); } catch (e) {}
  db = db || seed();
  const save = () => { try { localStorage.setItem(KEY, JSON.stringify(db)); } catch (e) {} };
  const user = () => db.users.find(u => u.id === db.session && u.active) || null;
  return {
    get db() { return db; }, save, user, hashDemo,
    // AM-02: remember the user that Django logged in
    fromServer(d) {
      let u = db.users.find(x => x.email === d.email);
      if (!u) { u = { id: db.next++, email: d.email, org: '', pass: '' }; db.users.push(u); }
      Object.assign(u, { name: d.name, role: d.role, active: true }); save(); return u;
    },
    // AM-08: put the analyses from the database in the list. Gives true when the list changed.
    setStudies(list) {
      const before = JSON.stringify(db.projects);
      const poly = b => b ? b.geometry.coordinates[0].slice(0, -1).map(([lng, lat]) => [lat, lng]) : null; // IP-02
      const old = s => db.projects.find(p => p.server === s.id)?.upload || { remote: true };               // IP-04
      const now = list.map(s => ({ id: 100000 + s.id, server: s.id, owner: db.session, name: s.name, area: s.area, poly: poly(s.boundary), geojson: s.boundary, y0: s.first_year, y1: s.second_year, upload: s.has_image ? old(s) : null, at: s.updated_at }));
      db.projects = [...db.projects.filter(p => !(p.server && p.owner === db.session)), ...now]; save();
      return JSON.stringify(db.projects) !== before;
    },
    id() { return db.next++; },
    project() { return db.projects.find(p => p.id === db.current && p.owner === db.session) || null; }
  };
})();
