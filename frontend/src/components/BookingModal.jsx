import { useState } from 'react'
import Modal from './Modal'
import { formatDate, formatPrice, formatTime } from '../utils/format'

const MAX_PER_BOOKING = 10

/** Lets the user pick a ticket count and confirm. `onConfirm(tickets)` must return a promise. */
export default function BookingModal({ event, onClose, onConfirm }) {
  const max = Math.min(event.seats_available, MAX_PER_BOOKING)
  const [tickets, setTickets] = useState(1)
  const [error, setError] = useState('')
  const [submitting, setSubmitting] = useState(false)

  const valid = Number.isInteger(tickets) && tickets >= 1 && tickets <= event.seats_available
  const total = valid ? event.price * tickets : 0

  async function submit(e) {
    e.preventDefault()
    if (!valid) return
    setSubmitting(true)
    setError('')
    try {
      await onConfirm(tickets)
    } catch (err) {
      setError(err.message)
      setSubmitting(false)
    }
  }

  return (
    <Modal title={event.name} subtitle={`${formatDate(event.starts_at)} · ${formatTime(event.starts_at)} · ${event.venue}`} onClose={onClose}>
      <form onSubmit={submit} className="space-y-5">
        <div>
          <label className="label" htmlFor="tickets">Number of tickets</label>
          <div className="flex items-center gap-3">
            <button type="button" className="btn-ghost h-11 w-11 p-0 text-lg" aria-label="Fewer tickets"
              onClick={() => setTickets((t) => Math.max(1, t - 1))} disabled={tickets <= 1}>−</button>
            <input
              id="tickets"
              type="number"
              min={1}
              max={event.seats_available}
              step={1}
              value={Number.isNaN(tickets) ? '' : tickets}
              onChange={(e) => setTickets(e.target.value === '' ? NaN : Number(e.target.value))}
              className="input w-24 text-center text-lg font-bold"
            />
            <button type="button" className="btn-ghost h-11 w-11 p-0 text-lg" aria-label="More tickets"
              onClick={() => setTickets((t) => Math.min(max, (t || 0) + 1))} disabled={tickets >= max}>+</button>
          </div>
          <p className="mt-2 text-xs text-stone-500">
            {event.seats_available} seat{event.seats_available === 1 ? '' : 's'} available
            {event.seats_available > MAX_PER_BOOKING && ` · up to ${MAX_PER_BOOKING} with the buttons`}
          </p>
          {!valid && (
            <p className="mt-2 text-sm text-red-600">
              Enter a whole number between 1 and {event.seats_available}.
            </p>
          )}
        </div>

        <div className="flex items-center justify-between rounded-2xl bg-stone-100 px-4 py-3">
          <span className="text-sm text-stone-600">
            {valid ? `${tickets} × ${formatPrice(event.price)}` : 'Total'}
          </span>
          <span className="font-display text-2xl font-bold text-ink" data-testid="total">{formatPrice(total)}</span>
        </div>

        {error && <p className="rounded-xl bg-red-50 px-3 py-2 text-sm text-red-700">{error}</p>}

        <button type="submit" className="btn-primary w-full py-3" disabled={!valid || submitting}>
          {submitting ? 'Booking…' : 'Confirm booking'}
        </button>
      </form>
    </Modal>
  )
}
