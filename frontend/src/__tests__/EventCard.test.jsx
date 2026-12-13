import { render, screen } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import EventCard from '../components/EventCard'

const base = {
  id: 1, code: 'ROCK-1', name: 'Rock Night', venue: 'Arena', category: 'concert',
  starts_at: new Date(Date.now() + 86_400_000).toISOString(), price: 500, seats_available: 20,
}
const noop = () => {}

function renderCard(event, props = {}) {
  return render(<EventCard event={event} onBook={noop} onEdit={noop} onDelete={noop} onAddSeats={noop} {...props} />)
}

it('enables Book for an upcoming event with seats and calls onBook', async () => {
  const onBook = vi.fn()
  renderCard(base, { onBook })
  await userEvent.click(screen.getByRole('button', { name: /book rock night/i }))
  expect(onBook).toHaveBeenCalledWith(base)
})

it('disables Book when sold out', () => {
  renderCard({ ...base, seats_available: 0 })
  expect(screen.getByRole('button', { name: /book rock night/i })).toBeDisabled()
})

it('disables Book when the event has started', () => {
  renderCard({ ...base, starts_at: new Date(Date.now() - 60_000).toISOString() })
  const button = screen.getByRole('button', { name: /book rock night/i })
  expect(button).toBeDisabled()
  expect(button).toHaveTextContent('Started')
})

it('shows admin controls only for admins', () => {
  const { rerender } = renderCard(base)
  expect(screen.queryByText('Edit')).not.toBeInTheDocument()
  rerender(<EventCard event={base} isAdmin onBook={noop} onEdit={noop} onDelete={noop} onAddSeats={noop} />)
  expect(screen.getByText('Edit')).toBeInTheDocument()
  expect(screen.getByText('+ Seats')).toBeInTheDocument()
  expect(screen.getByText('Delete')).toBeInTheDocument()
})
