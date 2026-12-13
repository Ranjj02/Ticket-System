import CategoryBadge from './CategoryBadge'
import { eventStatus, formatDate, formatPrice, formatTime } from '../utils/format'

/**
 * A ticket-shaped card for one event. Admin actions render only when `isAdmin`.
 */
export default function EventCard({ event, isAdmin, onBook, onEdit, onDelete, onAddSeats, index = 0 }) {
  const status = eventStatus(event)
  const date = new Date(event.starts_at)

  return (
    <article
      className="card animate-rise flex flex-col overflow-hidden transition hover:-translate-y-0.5 hover:shadow-md"
      style={{ animationDelay: `${Math.min(index, 8) * 40}ms` }}
    >
      <div className="flex gap-4 p-5">
        <div className="flex w-14 shrink-0 flex-col items-center rounded-xl bg-ink py-2 text-white">
          <span className="text-[10px] font-semibold uppercase tracking-widest text-brand-400">
            {date.toLocaleDateString('en-IN', { month: 'short' })}
          </span>
          <span className="font-display text-2xl font-bold leading-none">{date.getDate()}</span>
        </div>
        <div className="min-w-0 flex-1">
          <div className="mb-1.5 flex flex-wrap items-center gap-2">
            <CategoryBadge category={event.category} />
            <span className="font-mono text-[11px] text-stone-400">{event.code}</span>
          </div>
          <h3 className="font-display text-lg font-bold leading-snug text-ink">{event.name}</h3>
          <p className="mt-1 truncate text-sm text-stone-500" title={event.venue}>📍 {event.venue}</p>
          <p className="text-sm text-stone-500">
            🕒 {formatDate(event.starts_at)} · {formatTime(event.starts_at)}
          </p>
        </div>
      </div>

      {/* perforation */}
      <div className="relative mx-5 border-t-2 border-dashed border-stone-200" />

      <div className="mt-auto flex items-center justify-between gap-3 p-5 pt-4">
        <div>
          <p className="font-display text-xl font-bold text-ink">{formatPrice(event.price)}</p>
          <p
            className={`text-xs font-medium ${
              status.soldOut ? 'text-red-600' : status.fewLeft ? 'text-brand-600' : 'text-stone-500'
            }`}
          >
            {status.soldOut ? 'Sold out' : `${event.seats_available} seat${event.seats_available === 1 ? '' : 's'} left`}
          </p>
        </div>
        <button
          className="btn-primary"
          disabled={!status.bookable}
          onClick={() => onBook(event)}
          aria-label={`Book ${event.name}`}
        >
          {status.label || 'Book'}
        </button>
      </div>

      {isAdmin && (
        <div className="flex gap-1 border-t border-stone-100 bg-stone-50 px-3 py-2">
          <button className="rounded-lg px-3 py-1.5 text-xs font-semibold text-stone-600 hover:bg-white" onClick={() => onEdit(event)}>
            Edit
          </button>
          <button className="rounded-lg px-3 py-1.5 text-xs font-semibold text-stone-600 hover:bg-white" onClick={() => onAddSeats(event)}>
            + Seats
          </button>
          <button className="ml-auto rounded-lg px-3 py-1.5 text-xs font-semibold text-red-600 hover:bg-red-50" onClick={() => onDelete(event)}>
            Delete
          </button>
        </div>
      )}
    </article>
  )
}
