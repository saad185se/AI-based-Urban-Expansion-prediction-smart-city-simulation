/* Talks to the Django backend.
   api() gives null when there is no backend (index.html opened as a file) or nobody is logged in on the server yet.
   Then the page keeps using the browser storage in store.js. Remove that fallback when AM-02 is connected. */
async function api(path, body) {
  if (location.protocol === 'file:') return null;
  const token = document.cookie.match(/csrftoken=([^;]+)/)?.[1] || '';
  const isFile = body instanceof FormData; // IP-04: a file is sent as it is, other data as JSON
  const headers = { 'X-CSRFToken': token };
  if (!isFile) headers['Content-Type'] = 'application/json';
  try {
    const r = await fetch('/api/' + path, body ? { method: 'POST', headers, body: isFile ? body : JSON.stringify(body) } : {});
    if (r.status === 401 || r.status === 404) return null;
    return await r.json(); // on a mistake this is { error: '...' }
  } catch (e) { return { error: 'The server did not answer. Try again.' }; }
}
