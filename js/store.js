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
    id() { return db.next++; },
    project() { return db.projects.find(p => p.id === db.current && p.owner === db.session) || null; }
  };
})();
