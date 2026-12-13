import { render, screen } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import BookingModal from '../components/BookingModal'

const event = {
  id: 1, code: 'E', name: 'Jazz', venue: 'Club', category: 'concert',
  starts_at: new Date(Date.now() + 86_400_000).toISOString(), price: 100, seats_available: 3,
}

it('updates the total as tickets change and confirms with the count', async () => {
  const onConfirm = vi.fn().mockResolvedValue()
  render(<BookingModal event={event} onClose={() => {}} onConfirm={onConfirm} />)
  await userEvent.click(screen.getByLabelText('More tickets'))
  expect(screen.getByTestId('total')).toHaveTextContent('200')
  await userEvent.click(screen.getByRole('button', { name: /confirm booking/i }))
  expect(onConfirm).toHaveBeenCalledWith(2)
})

it('does not allow more tickets than seats available', async () => {
  render(<BookingModal event={event} onClose={() => {}} onConfirm={vi.fn()} />)
  const input = screen.getByLabelText('Number of tickets')
  await userEvent.clear(input)
  await userEvent.type(input, '5')
  expect(screen.getByText(/whole number between 1 and 3/i)).toBeInTheDocument()
  expect(screen.getByRole('button', { name: /confirm booking/i })).toBeDisabled()
})

it('shows the server error when booking fails', async () => {
  const onConfirm = vi.fn().mockRejectedValue(new Error('Only 1 seat(s) available'))
  render(<BookingModal event={event} onClose={() => {}} onConfirm={onConfirm} />)
  await userEvent.click(screen.getByRole('button', { name: /confirm booking/i }))
  expect(await screen.findByText('Only 1 seat(s) available')).toBeInTheDocument()
})
