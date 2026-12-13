// AGENTIC_SDLC_HTTP_CLIENT: the platform's request helper. Do not edit or replace it.
// Every API call goes through `request` (or `http.get/post/put/patch/delete`):
// the /api base, JSON in and out, and readable error messages. The api client file:
//   import { request } from './http.js';
//   one exported function per endpoint, calling request(<path after /api>, { params })
//   or request(<path>, { method: 'POST', body: payload }).
export const API_BASE = '/api';

function toQuery(params) {
  if (!params) return '';
  const search = new URLSearchParams();
  Object.entries(params).forEach(([key, value]) => {
    if (value === undefined || value === null || value === '') return;
    if (Array.isArray(value)) value.forEach((item) => search.append(key, String(item)));
    else search.append(key, String(value));
  });
  const text = search.toString();
  return text ? `?${text}` : '';
}

function withBase(path) {
  const clean = String(path || '');
  // No regex literal here: a `//` inside one reads as a comment to line scanners.
  const absolute = clean.startsWith('http:') || clean.startsWith('https:');
  if (absolute || clean === API_BASE || clean.startsWith(`${API_BASE}/`)) return clean;
  return `${API_BASE}${clean.startsWith('/') ? '' : '/'}${clean}`;
}

function messageFrom(data, status) {
  const detail = data && typeof data === 'object' ? (data.detail ?? data.message ?? data.error) : data;
  if (Array.isArray(detail)) {
    return detail
      .map((item) => {
        if (!item || typeof item !== 'object') return String(item);
        const where = Array.isArray(item.loc) ? item.loc.filter((part) => part !== 'body').join('.') : '';
        const what = item.msg || item.message || 'is not valid';
        return where ? `${where}: ${what}` : what;
      })
      .join('; ');
  }
  if (detail && typeof detail === 'object') return detail.message || detail.error || `Request failed (${status})`;
  if (typeof detail === 'string' && detail.trim()) return detail;
  return `Request failed (${status})`;
}

async function readBody(response) {
  if (response.status === 204) return null;
  if (typeof response.text === 'function') {
    const text = await response.text();
    if (!text) return null;
    try {
      return JSON.parse(text);
    } catch (error) {
      return text;
    }
  }
  if (typeof response.json === 'function') {
    try {
      return await response.json();
    } catch (error) {
      return null;
    }
  }
  return null;
}

export async function request(path, options = {}) {
  const { method = 'GET', params, body, headers, signal } = options;
  const hasBody = body !== undefined && body !== null;
  const isForm = typeof FormData !== 'undefined' && body instanceof FormData;
  const response = await fetch(`${withBase(path)}${toQuery(params)}`, {
    method,
    signal,
    headers: {
      Accept: 'application/json',
      ...(hasBody && !isForm ? { 'Content-Type': 'application/json' } : {}),
      ...(headers || {}),
    },
    body: hasBody ? (isForm ? body : JSON.stringify(body)) : undefined,
  });
  const data = await readBody(response);
  const failed = response.ok === false || (typeof response.status === 'number' && response.status >= 400);
  if (failed) {
    const error = new Error(messageFrom(data, response.status));
    error.status = response.status;
    error.data = data;
    throw error;
  }
  return data;
}

export const http = {
  get: (path, params, options = {}) => request(path, { ...options, method: 'GET', params }),
  post: (path, body, options = {}) => request(path, { ...options, method: 'POST', body }),
  put: (path, body, options = {}) => request(path, { ...options, method: 'PUT', body }),
  patch: (path, body, options = {}) => request(path, { ...options, method: 'PATCH', body }),
  delete: (path, options = {}) => request(path, { ...options, method: 'DELETE' }),
};

export default http;
