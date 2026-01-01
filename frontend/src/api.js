export function apiUrl(path) {
  const base = import.meta.env.VITE_API_URL || ''
  // ensure path starts with '/'
  return base + path
}

export async function apiFetch(path, options = {}) {
  const url = apiUrl(path)
  const headers = options.headers || {}
  const token = localStorage.getItem('adbms_token')
  if (token) {
    headers['Authorization'] = `Bearer ${token}`
  }
  if (!headers['Content-Type'] && options.body) {
    headers['Content-Type'] = 'application/json'
  }
  const res = await fetch(url, { ...options, headers })
  if (!res.ok) {
    const txt = await res.text()
    throw new Error(txt || res.statusText)
  }
  return res.json()
}
