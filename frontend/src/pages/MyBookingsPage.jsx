import { useCallback, useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import { api } from '../api/client'
import { useToast } from '../components/Toast'
import CategoryBadge from '../components/CategoryBadge'
import ConfirmModal from '../components/ConfirmModal'
import Spinner from '../components/Spinner'
import { formatDate, formatPrice, formatTime } from '../utils/format'

function StatusPill({ booking }) {
  const past = new Date(booking.event.starts_at) <= new Date()
  const [text, style] =
    booking.status === 'cancelled'
      ? ['Cancelled', 'bg-stone-200 text-stone-600']
      : past
        ? ['Attended', 'bg-sky-100 text-sky-700']
        : ['Confirmed', 'bg-emerald-100 text-emerald-700']
  return <span className={`rounded-full px-2.5 py-1 text-xs font-semibold ${style}`}>{text}</span>
}

export default function MyBookingsPage() {
  const toast = useToast()
  const [bookings, setBookings] = useState([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')
  const [cancelling, setCancelling] = useState(null)

  const load = useCallback(async () => {
    try {
      setBookings(await api.myBookings())
    } catch (err) {
      setError(err.message)
    } finally {
      setLoading(false)
    }
  }, [])

  useEffect(() => {
    load()
  }, [load])

  async function cancel() {
    await api.cancelBooking(cancelling.id)
    toast('Booking cancelled. Seats returned.')
    setCancelling(null)
    load()
  }

  return (
    <main className="mx-auto max-w-4xl px-4 py-8 sm:px-6 sm:py-12">
      <h1 className="mb-8 font-display text-3xl font-bold text-ink sm:text-4xl">My bookings</h1>

      {loading ? (
        <Spinner className="py-20" />
      ) : error ? (
        <div className="card p-8 text-center text-red-700">{error}</div>
      ) : bookings.length === 0 ? (
        <div className="card flex flex-col items-center gap-3 p-12 text-center">
          <span className="text-4xl">🎫</span>
          <p className="font-display text-lg font-bold text-ink">No bookings yet</p>
          <Link to="/" className="btn-primary">Browse events</Link>
        </div>
      ) : (
        <ul className="space-y-4">
          {bookings.map((b, i) => (
            <li
              key={b.id}
              className={`card animate-rise flex flex-col gap-4 p-5 sm:flex-row sm:items-center ${b.status === 'cancelled' ? 'opacity-60' : ''}`}
              style={{ animationDelay: `${Math.min(i, 8) * 40}ms` }}
            >
              <div className="min-w-0 flex-1">
                <div className="mb-1.5 flex flex-wrap items-center gap-2">
                  <StatusPill booking={b} />
                  <CategoryBadge category={b.event.category} />
                  <span className="font-mono text-[11px] text-stone-400">#{String(b.id).padStart(5, '0')}</span>
                </div>
                <h2 className="font-display text-lg font-bold text-ink">{b.event.name}</h2>
                <p className="text-sm text-stone-500">
                  {formatDate(b.event.starts_at)} · {formatTime(b.event.starts_at)} · {b.event.venue}
                </p>
                <p className="mt-1 text-xs text-stone-400">Booked {formatDate(b.booked_at)} at {formatTime(b.booked_at)}</p>
              </div>
              <div className="flex items-center justify-between gap-6 border-t border-dashed border-stone-200 pt-4 sm:flex-col sm:items-end sm:border-l sm:border-t-0 sm:pl-6 sm:pt-0">
                <div className="sm:text-right">
                  <p className="font-display text-xl font-bold text-ink">{formatPrice(b.total_price)}</p>
                  <p className="text-xs text-stone-500">{b.tickets} ticket{b.tickets === 1 ? '' : 's'}</p>
                </div>
                {b.can_cancel && (
                  <button className="btn-danger py-1.5" onClick={() => setCancelling(b)}>Cancel</button>
                )}
              </div>
            </li>
          ))}
        </ul>
      )}

      {cancelling && (
        <ConfirmModal
          title="Cancel this booking?"
          message={`${cancelling.tickets} ticket(s) for “${cancelling.event.name}” will be released.`}
          confirmLabel="Cancel booking"
          onClose={() => setCancelling(null)}
          onConfirm={cancel}
        />
      )}
    </main>
  )
}
