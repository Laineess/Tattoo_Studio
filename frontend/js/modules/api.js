/**
 * js/modules/api.js
 * Cliente HTTP al backend FastAPI
 */

export const CONFIG = {
  apiBase: (location.hostname === 'localhost' || location.hostname === '127.0.0.1')
    ? `http://${location.hostname}:8000/api/v1`
    : '/api/v1',
  timeout: 15000,
};

class APIError extends Error {
  constructor(message, status) { super(message); this.status = status; }
}

async function request(method, path, { body, formData, auth = false } = {}) {
  const url = `${CONFIG.apiBase}${path}`;
  const controller = new AbortController();
  const timer = setTimeout(() => controller.abort(), CONFIG.timeout);

  const headers = {};
  let payload;
  if (formData) {
    payload = formData;  // no settear Content-Type (boundary auto)
  } else if (body !== undefined) {
    headers['Content-Type'] = 'application/json';
    payload = JSON.stringify(body);
  }

  if (auth) {
    const token = localStorage.getItem('access_token');
    if (token) headers['Authorization'] = `Bearer ${token}`;
  }

  try {
    const res = await fetch(url, { method, headers, body: payload, signal: controller.signal });
    clearTimeout(timer);
    const isJSON = res.headers.get('content-type')?.includes('application/json');
    const data = isJSON ? await res.json().catch(() => ({})) : await res.blob();
    if (!res.ok) {
      const msg = data?.detail || data?.message || `HTTP ${res.status}`;
      throw new APIError(typeof msg === 'string' ? msg : JSON.stringify(msg), res.status);
    }
    return data;
  } catch (err) {
    clearTimeout(timer);
    if (err.name === 'AbortError') throw new APIError('Tiempo de espera agotado', 0);
    throw err;
  }
}

export const api = {
  get:    (path, opts = {}) => request('GET',    path, opts),
  post:   (path, body, opts = {}) => request('POST',   path, { ...opts, body }),
  put:    (path, body, opts = {}) => request('PUT',    path, { ...opts, body }),
  patch:  (path, body, opts = {}) => request('PATCH',  path, { ...opts, body }),
  delete: (path, opts = {}) => request('DELETE', path, opts),
  upload: (path, formData, opts = {}) => request('POST', path, { ...opts, formData }),
};
