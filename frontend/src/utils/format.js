/** Formatting and event-status helpers shared across components. */

export const CATEGORIES = ['concert', 'conference', 'sports', 'theatre', 'comedy', 'festival', 'other']

const money = new Intl.NumberFormat('en-IN', { style: 'currency', currency: 'INR', maximumFractionDigits: 2 })

export function formatPrice(value) {
  return Number(value) === 0 ? 'Free' : money.format(value)
}

export function formatDate(iso) {
  return new Date(iso).toLocaleDateString('en-IN', { weekday: 'short', day: 'numeric', month: 'short', year: 'numeric' })
}

export function formatTime(iso) {
  return new Date(iso).toLocaleTimeString('en-IN', { hour: 'numeric', minute: '2-digit' })
}

/** Returns what the UI needs to decide whether an event can be booked. */
export function eventStatus(event, now = new Date()) {
  const started = new Date(event.starts_at) <= now
  const soldOut = event.seats_available <= 0
  return {
    started,
    soldOut,
    bookable: !started && !soldOut,
    fewLeft: !soldOut && event.seats_available <= 10,
    label: started ? 'Started' : soldOut ? 'Sold out' : null,
  }
}

/** ISO string -> value for <input type="datetime-local"> in the user's timezone. */
export function toLocalInput(iso) {
  const d = new Date(iso)
  const pad = (n) => String(n).padStart(2, '0')
  return `${d.getFullYear()}-${pad(d.getMonth() + 1)}-${pad(d.getDate())}T${pad(d.getHours())}:${pad(d.getMinutes())}`
}

/** <input type="datetime-local"> value (local time) -> UTC ISO string for the API. */
export function fromLocalInput(value) {
  return value ? new Date(value).toISOString() : ''
}
