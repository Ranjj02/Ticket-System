import { useState } from 'react'
import Modal from './Modal'

export default function AddSeatsModal({ event, onClose, onSave }) {
  const [seats, setSeats] = useState('50')
  const [error, setError] = useState('')
  const [saving, setSaving] = useState(false)
  const n = Number(seats)
  const valid = Number.isInteger(n) && n >= 1

  async function submit(e) {
    e.preventDefault()
    if (!valid) return
    setSaving(true)
    try {
      await onSave(n)
    } catch (err) {
      setError(err.message)
      setSaving(false)
    }
  }

  return (
    <Modal title="Add seats" subtitle={`${event.name} · currently ${event.seats_available} available`} onClose={onClose} width="max-w-sm">
      <form onSubmit={submit} className="space-y-4">
        <div>
          <label className="label" htmlFor="add-seats">Seats to add</label>
          <input id="add-seats" type="number" min="1" step="1" className="input" value={seats} onChange={(e) => setSeats(e.target.value)} />
          {!valid && <p className="mt-2 text-sm text-red-600">Enter a whole number of at least 1.</p>}
        </div>
        {error && <p className="rounded-xl bg-red-50 px-3 py-2 text-sm text-red-700">{error}</p>}
        <button type="submit" className="btn-primary w-full" disabled={!valid || saving}>
          {saving ? 'Adding…' : valid ? `Add ${n} seat${n === 1 ? '' : 's'}` : 'Add seats'}
        </button>
      </form>
    </Modal>
  )
}
