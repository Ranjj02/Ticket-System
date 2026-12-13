import { eventStatus, formatPrice, fromLocalInput, toLocalInput } from '../utils/format'

const inFuture = new Date(Date.now() + 86_400_000).toISOString()
const inPast = new Date(Date.now() - 86_400_000).toISOString()

describe('eventStatus', () => {
  it('is bookable when upcoming with seats', () => {
    expect(eventStatus({ starts_at: inFuture, seats_available: 50 })).toMatchObject({ bookable: true, label: null })
  })
  it('is not bookable when sold out', () => {
    expect(eventStatus({ starts_at: inFuture, seats_available: 0 })).toMatchObject({ bookable: false, soldOut: true, label: 'Sold out' })
  })
  it('is not bookable once started', () => {
    expect(eventStatus({ starts_at: inPast, seats_available: 50 })).toMatchObject({ bookable: false, started: true, label: 'Started' })
  })
  it('flags few seats left', () => {
    expect(eventStatus({ starts_at: inFuture, seats_available: 3 }).fewLeft).toBe(true)
  })
})

describe('formatting', () => {
  it('shows Free for zero price', () => expect(formatPrice(0)).toBe('Free'))
  it('formats rupees', () => expect(formatPrice(1499)).toContain('1,499'))
  it('round-trips datetime-local values', () => {
    const iso = '2027-03-04T10:30:00.000Z'
    expect(fromLocalInput(toLocalInput(iso))).toBe(iso)
  })
})
