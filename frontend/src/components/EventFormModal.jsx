import { useState } from 'react'
import Modal from './Modal'
import { CATEGORIES, fromLocalInput, toLocalInput } from '../utils/format'

const EMPTY = { code: '', name: '', venue: '', category: 'concert', starts_at: '', price: '', seats_available: '' }

/** Admin form for creating (no `event`) or editing (with `event`) an event. */
export default function EventFormModal({ event, onClose, onSave }) {
  const editing = Boolean(event)
  const [form, setForm] = useState(
    editing ? { ...event, starts_at: toLocalInput(event.starts_at) } : EMPTY,
  )
  const [error, setError] = useState('')
  const [saving, setSaving] = useState(false)

  const set = (field) => (e) => setForm((f) => ({ ...f, [field]: e.target.value }))

  async function submit(e) {
    e.preventDefault()
    setError('')
    const payload = {
      code: form.code.trim(),
      name: form.name.trim(),
      venue: form.venue.trim(),
      category: form.category,
      starts_at: fromLocalInput(form.starts_at),
      price: Number(form.price),
      seats_available: Number(form.seats_available),
    }
    if (!Number.isInteger(payload.seats_available) || payload.seats_available < 0) {
      setError('Seats must be a whole number of 0 or more')
      return
    }
    setSaving(true)
    try {
      await onSave(payload)
    } catch (err) {
      setError(err.message)
      setSaving(false)
    }
  }

  return (
    <Modal title={editing ? 'Edit event' : 'New event'} onClose={onClose} width="max-w-lg">
      <form onSubmit={submit} className="grid grid-cols-2 gap-4">
        <div className="col-span-2 sm:col-span-1">
          <label className="label" htmlFor="code">Event code</label>
          <input id="code" className="input font-mono uppercase" required maxLength={50} value={form.code} onChange={set('code')} placeholder="ROCK-2027" />
        </div>
        <div className="col-span-2 sm:col-span-1">
          <label className="label" htmlFor="category">Category</label>
          <select id="category" className="input capitalize" value={form.category} onChange={set('category')}>
            {CATEGORIES.map((c) => <option key={c} value={c}>{c}</option>)}
          </select>
        </div>
        <div className="col-span-2">
          <label className="label" htmlFor="name">Name</label>
          <input id="name" className="input" required maxLength={200} value={form.name} onChange={set('name')} />
        </div>
        <div className="col-span-2">
          <label className="label" htmlFor="venue">Venue</label>
          <input id="venue" className="input" required maxLength={200} value={form.venue} onChange={set('venue')} />
        </div>
        <div className="col-span-2">
          <label className="label" htmlFor="starts_at">Date &amp; time</label>
          <input id="starts_at" type="datetime-local" className="input" required value={form.starts_at} onChange={set('starts_at')} />
        </div>
        <div>
          <label className="label" htmlFor="price">Ticket price (₹)</label>
          <input id="price" type="number" min="0" step="0.01" className="input" required value={form.price} onChange={set('price')} />
        </div>
        <div>
          <label className="label" htmlFor="seats">Seats available</label>
          <input id="seats" type="number" min="0" step="1" className="input" required value={form.seats_available} onChange={set('seats_available')} />
        </div>

        {error && <p className="col-span-2 rounded-xl bg-red-50 px-3 py-2 text-sm text-red-700">{error}</p>}

        <div className="col-span-2 flex justify-end gap-2 pt-2">
          <button type="button" className="btn-ghost" onClick={onClose}>Cancel</button>
          <button type="submit" className="btn-primary" disabled={saving}>
            {saving ? 'Saving…' : editing ? 'Save changes' : 'Create event'}
          </button>
        </div>
      </form>
    </Modal>
  )
}
