import { useState } from 'react'
import { CATEGORIES } from '../utils/format'

export const EMPTY_FILTERS = {
  q: '', venue: '', category: '', date_from: '', date_to: '', min_price: '', max_price: '',
}

/** Search box + category chips + collapsible advanced filters (venue, dates, price). */
export default function SearchFilters({ filters, onChange }) {
  const [open, setOpen] = useState(false)
  const set = (field) => (e) => onChange({ ...filters, [field]: e.target.value })
  const activeAdvanced = ['venue', 'date_from', 'date_to', 'min_price', 'max_price'].filter((k) => filters[k]).length

  return (
    <div className="space-y-4">
      <div className="flex gap-2">
        <div className="relative flex-1">
          <span className="pointer-events-none absolute inset-y-0 left-3.5 flex items-center text-stone-400">⌕</span>
          <input
            className="input h-12 pl-9 text-base"
            placeholder="Search events by name, venue or code…"
            value={filters.q}
            onChange={set('q')}
            aria-label="Search events"
          />
        </div>
        <button className="btn-ghost h-12" onClick={() => setOpen((o) => !o)} aria-expanded={open}>
          Filters{activeAdvanced > 0 && <span className="rounded-full bg-brand-500 px-1.5 text-xs text-white">{activeAdvanced}</span>}
        </button>
      </div>

      <div className="flex flex-wrap gap-2" role="group" aria-label="Category">
        {['', ...CATEGORIES].map((c) => (
          <button
            key={c || 'all'}
            onClick={() => onChange({ ...filters, category: c })}
            className={`rounded-full px-3.5 py-1.5 text-sm font-medium capitalize transition ${
              filters.category === c ? 'bg-ink text-white' : 'bg-white text-stone-600 ring-1 ring-stone-200 hover:ring-stone-400'
            }`}
          >
            {c || 'All'}
          </button>
        ))}
      </div>

      {open && (
        <div className="card animate-rise grid gap-4 p-4 sm:grid-cols-2 lg:grid-cols-5">
          <div className="lg:col-span-1">
            <label className="label" htmlFor="f-venue">Venue</label>
            <input id="f-venue" className="input" value={filters.venue} onChange={set('venue')} placeholder="Any" />
          </div>
          <div>
            <label className="label" htmlFor="f-from">From</label>
            <input id="f-from" type="date" className="input" value={filters.date_from} onChange={set('date_from')} />
          </div>
          <div>
            <label className="label" htmlFor="f-to">To</label>
            <input id="f-to" type="date" className="input" value={filters.date_to} onChange={set('date_to')} />
          </div>
          <div>
            <label className="label" htmlFor="f-min">Min price</label>
            <input id="f-min" type="number" min="0" className="input" value={filters.min_price} onChange={set('min_price')} placeholder="₹0" />
          </div>
          <div>
            <label className="label" htmlFor="f-max">Max price</label>
            <input id="f-max" type="number" min="0" className="input" value={filters.max_price} onChange={set('max_price')} placeholder="Any" />
          </div>
          <div className="sm:col-span-2 lg:col-span-5">
            <button className="text-sm font-semibold text-brand-600 hover:underline" onClick={() => onChange(EMPTY_FILTERS)}>
              Clear all filters
            </button>
          </div>
        </div>
      )}
    </div>
  )
}

/** Convert UI filter state into API query params (date inputs -> full-day UTC range). */
export function toSearchParams(filters) {
  const params = { ...filters }
  if (filters.date_from) params.date_from = new Date(`${filters.date_from}T00:00:00`).toISOString()
  if (filters.date_to) params.date_to = new Date(`${filters.date_to}T23:59:59`).toISOString()
  return params
}
