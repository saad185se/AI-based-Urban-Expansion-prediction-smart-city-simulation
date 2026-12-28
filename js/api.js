/* Talks to the Django backend.
   api() gives null when there is no backend (index.html opened as a file) or nobody is logged in on the server yet.
   Then the page keeps using the browser storage in store.js. Remove that fallback when AM-02 is connected. */
async function api(path, body) {
  if (location.protocol === 'file:') return null;
  const token = document.cookie.match(/csrftoken=([^;]+)/)?.[1] || '';
  try {
    const r = await fetch('/api/' + path, body ? { method: 'POST', headers: { 'Content-Type': 'application/json', 'X-CSRFToken': token }, body: JSON.stringify(body) } : {});
    if (r.status === 401 || r.status === 404) return null;
    return await r.json(); // on a mistake this is { error: '...' }
  } catch (e) { return { error: 'The server did not answer. Try again.' }; }
}
