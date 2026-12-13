/**
 * Thin fetch wrapper for the backend API.
 * - Adds the JWT from localStorage
 * - Throws ApiError with the server's `detail` message on failure
 */
const BASE_URL = (import.meta.env.VITE_API_URL || '').replace(/\/$/, '')
export const TOKEN_KEY = 'encore.token'

export class ApiError extends Error {
  constructor(message, status) {
    super(message)
    this.status = status
  }
}

function readToken() {
  try {
    return localStorage.getItem(TOKEN_KEY)
  } catch {
    return null
  }
}

async function request(path, { method = 'GET', body, params } = {}) {
  const url = new URL(`${BASE_URL}${path}`, window.location.origin)
  Object.entries(params || {}).forEach(([key, value]) => {
    if (value !== '' && value !== null && value !== undefined) url.searchParams.set(key, value)
  })

  const headers = { Accept: 'application/json' }
  if (body !== undefined) headers['Content-Type'] = 'application/json'
  const token = readToken()
  if (token) headers.Authorization = `Bearer ${token}`

  let res
  try {
    res = await fetch(url, { method, headers, body: body !== undefined ? JSON.stringify(body) : undefined })
  } catch {
    throw new ApiError('Cannot reach the server. Is the backend running?', 0)
  }

  if (res.status === 204) return null
  const data = await res.json().catch(() => null)
  if (!res.ok) {
    if (res.status === 401) window.dispatchEvent(new Event('encore:unauthorized'))
    throw new ApiError(data?.detail || `Request failed (${res.status})`, res.status)
  }
  return data
}

export const api = {
  register: (payload) => request('/api/auth/register', { method: 'POST', body: payload }),
  login: (payload) => request('/api/auth/login', { method: 'POST', body: payload }),
  me: () => request('/api/auth/me'),

  listEvents: () => request('/api/events'),
  searchEvents: (filters) => request('/api/events/search', { params: filters }),
  createEvent: (payload) => request('/api/events', { method: 'POST', body: payload }),
  updateEvent: (id, payload) => request(`/api/events/${id}`, { method: 'PUT', body: payload }),
  deleteEvent: (id) => request(`/api/events/${id}`, { method: 'DELETE' }),
  addSeats: (id, seats) => request(`/api/events/${id}/add-seats`, { method: 'POST', body: { seats } }),

  bookEvent: (id, tickets) => request(`/api/events/${id}/book`, { method: 'POST', body: { tickets } }),
  myBookings: () => request('/api/bookings/me'),
  cancelBooking: (id) => request(`/api/bookings/${id}/cancel`, { method: 'POST' }),
}
