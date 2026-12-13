import { useCallback, useEffect, useState } from 'react'
import { api } from '../api/client'
import { useAuth } from '../context/AuthContext'
import { useToast } from '../components/Toast'
import AddSeatsModal from '../components/AddSeatsModal'
import BookingModal from '../components/BookingModal'
import ConfirmModal from '../components/ConfirmModal'
import EventCard from '../components/EventCard'
import EventFormModal from '../components/EventFormModal'
import SearchFilters, { EMPTY_FILTERS, toSearchParams } from '../components/SearchFilters'
import Spinner from '../components/Spinner'

/** Dashboard: upcoming events, search/filter, booking and admin management. */
export default function EventsPage() {
  const { user } = useAuth()
  const toast = useToast()
  const [filters, setFilters] = useState(EMPTY_FILTERS)
  const [events, setEvents] = useState([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')
  // Which modal is open: { type: 'book' | 'edit' | 'create' | 'seats' | 'delete', event? }
  const [modal, setModal] = useState(null)
  const close = useCallback(() => setModal(null), [])

  const load = useCallback(async (f) => {
    setError('')
    try {
      const hasFilters = Object.values(f).some(Boolean)
      setEvents(hasFilters ? await api.searchEvents(toSearchParams(f)) : await api.listEvents())
    } catch (err) {
      setError(err.message)
    } finally {
      setLoading(false)
    }
  }, [])

  // Debounce so typing in the search box doesn't fire a request per keystroke.
  useEffect(() => {
    const t = setTimeout(() => load(filters), 250)
    return () => clearTimeout(t)
  }, [filters, load])

  const refresh = () => load(filters)

  const handlers = {
    book: async (tickets) => {
      await api.bookEvent(modal.event.id, tickets)
      close()
      toast(`Booked ${tickets} ticket${tickets === 1 ? '' : 's'} for ${modal.event.name}`)
      refresh()
    },
    save: async (payload) => {
      if (modal.type === 'edit') await api.updateEvent(modal.event.id, payload)
      else await api.createEvent(payload)
      close()
      toast(modal.type === 'edit' ? 'Event updated' : 'Event created')
      refresh()
    },
    seats: async (seats) => {
      await api.addSeats(modal.event.id, seats)
      close()
      toast(`Added ${seats} seats`)
      refresh()
    },
    remove: async () => {
      await api.deleteEvent(modal.event.id)
      close()
      toast('Event deleted')
      refresh()
    },
  }

  return (
    <main className="mx-auto max-w-6xl px-4 py-8 sm:px-6 sm:py-12">
      <div className="mb-8 flex flex-wrap items-end justify-between gap-4">
        <div>
          <p className="text-sm font-semibold uppercase tracking-widest text-brand-600">Hi {user.name.split(' ')[0]} 👋</p>
          <h1 className="font-display text-3xl font-bold text-ink sm:text-4xl">Upcoming events</h1>
        </div>
        {user.is_admin && (
          <button className="btn-dark" onClick={() => setModal({ type: 'create' })}>+ New event</button>
        )}
      </div>

      <SearchFilters filters={filters} onChange={setFilters} />

      <section className="mt-8">
        {loading ? (
          <Spinner className="py-20" />
        ) : error ? (
          <div className="card p-8 text-center text-red-700">{error}</div>
        ) : events.length === 0 ? (
          <div className="card flex flex-col items-center gap-2 p-12 text-center">
            <span className="text-4xl">🎟️</span>
            <p className="font-display text-lg font-bold text-ink">No events found</p>
            <p className="text-sm text-stone-500">Try a different search or clear your filters.</p>
          </div>
        ) : (
          <>
            <p className="mb-4 text-sm text-stone-500">{events.length} event{events.length === 1 ? '' : 's'}</p>
            <div className="grid gap-5 sm:grid-cols-2 lg:grid-cols-3">
              {events.map((event, i) => (
                <EventCard
                  key={event.id}
                  index={i}
                  event={event}
                  isAdmin={user.is_admin}
                  onBook={(e) => setModal({ type: 'book', event: e })}
                  onEdit={(e) => setModal({ type: 'edit', event: e })}
                  onAddSeats={(e) => setModal({ type: 'seats', event: e })}
                  onDelete={(e) => setModal({ type: 'delete', event: e })}
                />
              ))}
            </div>
          </>
        )}
      </section>

      {modal?.type === 'book' && <BookingModal event={modal.event} onClose={close} onConfirm={handlers.book} />}
      {(modal?.type === 'edit' || modal?.type === 'create') && (
        <EventFormModal event={modal.event} onClose={close} onSave={handlers.save} />
      )}
      {modal?.type === 'seats' && <AddSeatsModal event={modal.event} onClose={close} onSave={handlers.seats} />}
      {modal?.type === 'delete' && (
        <ConfirmModal
          title="Delete event?"
          message={`“${modal.event.name}” and all its bookings will be permanently removed.`}
          confirmLabel="Delete event"
          onClose={close}
          onConfirm={handlers.remove}
        />
      )}
    </main>
  )
}
