
import { useCallback, useEffect, useState } from 'react'
import './App.css'

const API = (
  import.meta.env.VITE_API_URL || 'http://127.0.0.1:8000/api'
).replace(/\/+$/, '')

const emptyEvent = {
  event_code: '',
  name: '',
  venue: '',
  category: '',
  event_date: '',
  ticket_price: '',
  total_seats: '',
  available_seats: '',
}

function App() {
  const [token, setToken] = useState(localStorage.getItem('access') || '')
  const [user, setUser] = useState(() =>
    JSON.parse(localStorage.getItem('user') || 'null')
  )
  const [page, setPage] = useState('events')
  const [events, setEvents] = useState([])
  const [bookings, setBookings] = useState([])
  const [loading, setLoading] = useState(false)
  const [message, setMessage] = useState('')
  const [search, setSearch] = useState('')
  const [minPrice, setMinPrice] = useState('')
  const [maxPrice, setMaxPrice] = useState('')
  const [startDate, setStartDate] = useState('')
  const [endDate, setEndDate] = useState('')
  const [authMode, setAuthMode] = useState('login')
  const [authData, setAuthData] = useState({
    username: '',
    email: '',
    password: '',
    phone_number: '',
  })
  const [selectedEvent, setSelectedEvent] = useState(null)
  const [pendingEvent, setPendingEvent] = useState(null)
  const [ticketCount, setTicketCount] = useState(1)
  const [eventForm, setEventForm] = useState(emptyEvent)
  const [editingEvent, setEditingEvent] = useState(null)
  const [seatEvent, setSeatEvent] = useState(null)
  const [seatCount, setSeatCount] = useState(1)
  const [saving, setSaving] = useState(false)

  const headers = {
    'Content-Type': 'application/json',
    ...(token ? { Authorization: `Bearer ${token}` } : {}),
  }

  async function readResponse(response) {
    const data = await response.json().catch(() => ({}))

    if (!response.ok) {
      const detail = data.error || data.detail ||
        Object.values(data).flat().join(' ')
      throw new Error(detail || `Request failed (${response.status})`)
    }

    return data
  }

  const loadEvents = useCallback(async () => {
    setLoading(true)

    try {
      const params = new URLSearchParams()

      if (search) params.append('search', search)
      if (minPrice) params.append('min_price', minPrice)
      if (maxPrice) params.append('max_price', maxPrice)
      if (startDate) params.append('start_date', startDate)
      if (endDate) params.append('end_date', endDate)

      const endpoint = params.toString()
        ? `${API}/events/search/?${params}`
        : `${API}/events/`

      const response = await fetch(endpoint)
      const data = await readResponse(response)

      setEvents(data)
    } catch (error) {
      setMessage(error.message)
    } finally {
      setLoading(false)
    }
  }, [search, minPrice, maxPrice, startDate, endDate])

  async function loadBookings() {
    if (!token) return

    try {
      const response = await fetch(`${API}/bookings/me/`, { headers })
      const data = await readResponse(response)

      setBookings(data)
    } catch (error) {
      setMessage(error.message)
    }
  }

  useEffect(() => {
    const timeoutId = window.setTimeout(() => {
      loadEvents()
    }, 0)

    return () => window.clearTimeout(timeoutId)
  }, [loadEvents])

  async function handleAuth(event) {
    event.preventDefault()
    setMessage('')

    const endpoint = authMode === 'login'
      ? `${API}/auth/login/`
      : `${API}/auth/register/`

    try {
      const response = await fetch(endpoint, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(authData),
      })

      const data = await readResponse(response)

      localStorage.setItem('access', data.access)
      localStorage.setItem('refresh', data.refresh)
      localStorage.setItem('user', JSON.stringify(data.user))

      setToken(data.access)
      setUser(data.user)
      setPage('events')

      setAuthData({
        username: '',
        email: '',
        password: '',
        phone_number: '',
      })

      if (pendingEvent) {
        setSelectedEvent(pendingEvent)
        setPendingEvent(null)
        setTicketCount(1)
        setMessage('Login successful. Complete your ticket booking.')
      } else {
        setMessage('Welcome! You are successfully signed in.')
      }

      await loadEvents()
    } catch (error) {
      setMessage(error.message)
    }
  }

  function logout() {
    localStorage.removeItem('access')
    localStorage.removeItem('refresh')
    localStorage.removeItem('user')

    setToken('')
    setUser(null)
    setBookings([])
    setSelectedEvent(null)
    setPendingEvent(null)
    setPage('events')
    setMessage('You have been logged out.')
  }

  async function bookEvent(event) {
    if (!token) {
      setPendingEvent(event)
      setSelectedEvent(null)
      setAuthMode('login')
      setPage('auth')
      setMessage('Please log in to continue booking this event.')
      return
    }

    const quantity = Number(ticketCount)

    if (!Number.isInteger(quantity) || quantity < 1 ||
        quantity > event.available_seats) {
      setMessage('Enter a valid ticket quantity.')
      return
    }

    try {
      const response = await fetch(`${API}/events/${event.id}/book/`, {
        method: 'POST',
        headers,
        body: JSON.stringify({ tickets: quantity }),
      })

      await readResponse(response)

      setMessage('Your tickets have been booked successfully!')
      setSelectedEvent(null)
      setTicketCount(1)

      await loadEvents()
      await loadBookings()
    } catch (error) {
      setMessage(error.message)
    }
  }

  async function cancelBooking(bookingId) {
    if (!window.confirm('Are you sure you want to cancel this booking?')) {
      return
    }

    try {
      const response = await fetch(
        `${API}/bookings/${bookingId}/cancel/`,
        { method: 'POST', headers }
      )

      await readResponse(response)

      setMessage('Booking cancelled successfully.')

      await loadBookings()
      await loadEvents()
    } catch (error) {
      setMessage(error.message)
    }
  }

  function startCreateEvent() {
    setEditingEvent(null)
    setEventForm(emptyEvent)
    setMessage('')
  }

  function startEditEvent(event) {
    setEditingEvent(event.id)

    setEventForm({
      event_code: event.event_code,
      name: event.name,
      venue: event.venue,
      category: event.category,
      event_date: event.event_date.slice(0, 16),
      ticket_price: event.ticket_price,
      total_seats: event.total_seats,
      available_seats: event.available_seats,
    })

    setMessage('')
    window.scrollTo({ top: 0, behavior: 'smooth' })
  }

  async function saveEvent(event) {
    event.preventDefault()
    setSaving(true)

    const payload = {
      ...eventForm,
      ticket_price: Number(eventForm.ticket_price),
      total_seats: Number(eventForm.total_seats),
      available_seats: Number(eventForm.available_seats),
    }

    try {
      const isEditing = editingEvent !== null

      const url = isEditing
        ? `${API}/events/${editingEvent}/`
        : `${API}/events/`

      const response = await fetch(url, {
        method: isEditing ? 'PUT' : 'POST',
        headers,
        body: JSON.stringify(payload),
      })

      await readResponse(response)

      setMessage(isEditing
        ? 'Event updated successfully.'
        : 'Event created successfully.')

      setEditingEvent(null)
      setEventForm(emptyEvent)

      await loadEvents()
    } catch (error) {
      setMessage(error.message)
    } finally {
      setSaving(false)
    }
  }

  async function deleteEvent(event) {
    if (!window.confirm(`Delete "${event.name}"? This cannot be undone.`)) {
      return
    }

    try {
      const response = await fetch(`${API}/events/${event.id}/`, {
        method: 'DELETE',
        headers,
      })

      await readResponse(response)

      setMessage('Event deleted successfully.')

      await loadEvents()
    } catch (error) {
      setMessage(error.message)
    }
  }

  async function addSeats() {
    const quantity = Number(seatCount)

    if (!Number.isInteger(quantity) || quantity < 1) {
      setMessage('Enter a whole number of seats greater than zero.')
      return
    }

    try {
      const response = await fetch(
        `${API}/events/${seatEvent.id}/add-seats/`,
        {
          method: 'POST',
          headers,
          body: JSON.stringify({ seats: quantity }),
        }
      )

      await readResponse(response)

      setMessage(`${quantity} seats added successfully.`)
      setSeatEvent(null)
      setSeatCount(1)

      await loadEvents()
    } catch (error) {
      setMessage(error.message)
    }
  }

  function changePage(nextPage) {
    if (nextPage === 'bookings' && !token) {
      setAuthMode('login')
      setPage('auth')
      setMessage('Please log in to view your bookings.')
      return
    }

    if (nextPage === 'admin' && (!token || !user?.is_staff)) {
      setMessage('Administrator access is required.')
      return
    }

    setPage(nextPage)
    setMessage('')

    if (nextPage === 'bookings') loadBookings()
    if (nextPage === 'events' || nextPage === 'admin') loadEvents()
  }

  function handleBookClick(event) {
    if (!token) {
      setPendingEvent(event)
      setAuthMode('login')
      setPage('auth')
      setMessage('Please log in to continue booking this event.')
      return
    }

    setSelectedEvent(event)
    setTicketCount(1)
    setMessage('')
  }

  const inputStyle =
    'w-full rounded-xl border border-slate-200 bg-white px-4 py-3 text-sm outline-none transition focus:border-indigo-500 focus:ring-2 focus:ring-indigo-100'

  return (
    <div className="min-h-screen bg-slate-50 text-slate-800">
      <header className="sticky top-0 z-30 border-b border-slate-200 bg-white/95 backdrop-blur">
        <div className="mx-auto flex max-w-7xl flex-wrap items-center justify-between gap-4 px-5 py-4">
          <button
            onClick={() => changePage('events')}
            className="flex items-center gap-2 text-xl font-extrabold tracking-tight text-indigo-700"
          >
            <span className="rounded-xl bg-indigo-600 px-2 py-1 text-white">ET</span>
            Evently
          </button>

          <nav className="flex flex-wrap items-center gap-2 text-sm font-semibold">
            <button
              onClick={() => changePage('events')}
              className="rounded-lg px-3 py-2 hover:bg-indigo-50 hover:text-indigo-700"
            >
              Explore Events
            </button>

            {token && (
              <button
                onClick={() => changePage('bookings')}
                className="rounded-lg px-3 py-2 hover:bg-indigo-50 hover:text-indigo-700"
              >
                My Bookings
              </button>
            )}

            {token && user?.is_staff && (
              <button
                onClick={() => changePage('admin')}
                className="rounded-lg bg-indigo-50 px-3 py-2 text-indigo-700 hover:bg-indigo-100"
              >
                Admin Dashboard
              </button>
            )}

            {token ? (
              <>
                <span className="hidden text-slate-500 md:block">
                  Hi, {user?.username}
                </span>

                <button
                  onClick={logout}
                  className="rounded-xl bg-slate-900 px-4 py-2 text-white hover:bg-slate-700"
                >
                  Logout
                </button>
              </>
            ) : (
              <button
                onClick={() => changePage('auth')}
                className="rounded-xl bg-indigo-600 px-4 py-2 text-white hover:bg-indigo-700"
              >
                Login / Register
              </button>
            )}
          </nav>
        </div>
      </header>

      <main className="mx-auto max-w-7xl px-5 py-8">
        {message && (
          <div className="mb-6 flex items-center justify-between rounded-xl border border-indigo-100 bg-indigo-50 px-4 py-3 text-sm text-indigo-800">
            <span>{message}</span>
            <button
              onClick={() => setMessage('')}
              className="ml-3 font-bold"
            >
              ✕
            </button>
          </div>
        )}

        {page === 'events' && (
          <>
            <section className="overflow-hidden rounded-3xl bg-gradient-to-r from-indigo-700 via-indigo-600 to-violet-600 px-7 py-12 text-white shadow-xl md:px-12">
              <p className="mb-3 text-sm font-semibold uppercase tracking-widest text-indigo-200">
                Discover experiences
              </p>

              <h1 className="max-w-2xl text-3xl font-extrabold leading-tight md:text-5xl">
                Find your next unforgettable event.
              </h1>

              <p className="mt-4 max-w-xl text-sm leading-7 text-indigo-100 md:text-base">
                Explore conferences, workshops and experiences.
                Discover events and reserve your tickets easily.
              </p>

              <button
                onClick={() => document.getElementById('event-list')?.scrollIntoView({ behavior: 'smooth' })}
                className="mt-7 rounded-xl bg-white px-6 py-3 font-bold text-indigo-700 shadow hover:bg-indigo-50"
              >
                Explore Events →
              </button>
            </section>

            <section id="event-list" className="mt-10">
              <div className="mb-5">
                <h2 className="text-2xl font-bold text-slate-900">Explore Events</h2>
                <p className="mt-1 text-sm text-slate-500">
                  Search and filter events to find what interests you.
                </p>
              </div>

              <div className="grid gap-3 rounded-2xl border border-slate-200 bg-white p-5 shadow-sm md:grid-cols-5">
                <input
                  className={inputStyle}
                  placeholder="Search name, venue, category..."
                  value={search}
                  onChange={(e) => setSearch(e.target.value)}
                />

                <input
                  className={inputStyle}
                  type="date"
                  value={startDate}
                  onChange={(e) => setStartDate(e.target.value)}
                  title="Start date"
                />

                <input
                  className={inputStyle}
                  type="date"
                  value={endDate}
                  onChange={(e) => setEndDate(e.target.value)}
                  title="End date"
                />

                <input
                  className={inputStyle}
                  type="number"
                  min="0"
                  placeholder="Minimum price"
                  value={minPrice}
                  onChange={(e) => setMinPrice(e.target.value)}
                />

                <input
                  className={inputStyle}
                  type="number"
                  min="0"
                  placeholder="Maximum price"
                  value={maxPrice}
                  onChange={(e) => setMaxPrice(e.target.value)}
                />

                <button
                  onClick={loadEvents}
                  className="rounded-xl bg-indigo-600 px-5 py-3 font-semibold text-white hover:bg-indigo-700 md:col-span-5"
                >
                  Search Events
                </button>
              </div>

              <div className="mt-7 flex items-center justify-between">
                <h3 className="text-lg font-bold text-slate-900">Upcoming Events</h3>
                <span className="text-sm text-slate-500">{events.length} events found</span>
              </div>

              {loading ? (
                <p className="py-12 text-center text-slate-500">Loading events...</p>
              ) : events.length === 0 ? (
                <div className="mt-5 rounded-2xl border border-dashed border-slate-300 bg-white py-16 text-center">
                  <p className="text-lg font-semibold">No events found</p>
                  <p className="mt-2 text-sm text-slate-500">Try changing your search filters.</p>

                  <button
                    onClick={() => {
                      setSearch('')
                      setMinPrice('')
                      setMaxPrice('')
                      setStartDate('')
                      setEndDate('')
                      setTimeout(loadEvents, 0)
                    }}
                    className="mt-4 text-sm font-bold text-indigo-600"
                  >
                    Clear filters
                  </button>
                </div>
              ) : (
                <div className="mt-5 grid gap-6 sm:grid-cols-2 lg:grid-cols-3">
                  {events.map((event) => (
                    <article
                      key={event.id}
                      className="overflow-hidden rounded-2xl border border-slate-200 bg-white shadow-sm transition hover:-translate-y-1 hover:shadow-lg"
                    >
                      <div className="flex h-36 items-center justify-center bg-gradient-to-br from-indigo-100 to-violet-200">
                        <span className="text-5xl">🎟️</span>
                      </div>

                      <div className="p-5">
                        <span className="rounded-full bg-indigo-50 px-3 py-1 text-xs font-bold text-indigo-700">
                          {event.category}
                        </span>

                        <h3 className="mt-4 text-xl font-bold text-slate-900">
                          {event.name}
                        </h3>

                        <p className="mt-2 text-sm text-slate-500">📍 {event.venue}</p>
                        <p className="mt-2 text-sm text-slate-500">
                          📅 {new Date(event.event_date).toLocaleString()}
                        </p>

                        <div className="mt-5 flex items-center justify-between border-t border-slate-100 pt-4">
                          <div>
                            <p className="text-xs text-slate-500">Ticket price</p>
                            <p className="text-xl font-extrabold text-indigo-700">
                              ₹{event.ticket_price}
                            </p>
                          </div>

                          <span className="text-xs font-semibold text-slate-500">
                            {event.available_seats} seats left
                          </span>
                        </div>

                        <button
                          disabled={event.available_seats < 1 || new Date(event.event_date) <= new Date()}
                          onClick={() => handleBookClick(event)}
                          className="mt-5 w-full rounded-xl bg-indigo-600 px-4 py-3 font-semibold text-white hover:bg-indigo-700 disabled:cursor-not-allowed disabled:bg-slate-300"
                        >
                          {event.available_seats < 1
                            ? 'Sold Out'
                            : new Date(event.event_date) <= new Date()
                              ? 'Event Started'
                              : 'Book Tickets'}
                        </button>
                      </div>
                    </article>
                  ))}
                </div>
              )}
            </section>
          </>
        )}

        {page === 'auth' && (
          <section className="mx-auto mt-8 max-w-md rounded-3xl border border-slate-200 bg-white p-7 shadow-lg">
            <h1 className="text-3xl font-extrabold text-slate-900">
              {authMode === 'login' ? 'Welcome back' : 'Create account'}
            </h1>

            <p className="mt-2 text-sm text-slate-500">
              {authMode === 'login'
                ? 'Sign in to manage your event bookings.'
                : 'Register to start booking your tickets.'}
            </p>

            <form onSubmit={handleAuth} className="mt-7 space-y-4">
              <input
                className={inputStyle}
                placeholder="Username"
                required
                value={authData.username}
                onChange={(e) => setAuthData({ ...authData, username: e.target.value })}
              />

              {authMode === 'register' && (
                <>
                  <input
                    className={inputStyle}
                    type="email"
                    placeholder="Email address"
                    required
                    value={authData.email}
                    onChange={(e) => setAuthData({ ...authData, email: e.target.value })}
                  />

                  <input
                    className={inputStyle}
                    placeholder="Phone number"
                    value={authData.phone_number}
                    onChange={(e) => setAuthData({ ...authData, phone_number: e.target.value })}
                  />
                </>
              )}

              <input
                className={inputStyle}
                type="password"
                placeholder="Password"
                required
                value={authData.password}
                onChange={(e) => setAuthData({ ...authData, password: e.target.value })}
              />

              <button
                type="submit"
                className="w-full rounded-xl bg-indigo-600 py-3 font-bold text-white hover:bg-indigo-700"
              >
                {authMode === 'login' ? 'Sign In' : 'Create Account'}
              </button>
            </form>

            <p className="mt-6 text-center text-sm text-slate-500">
              {authMode === 'login' ? "Don't have an account?" : 'Already registered?'}

              <button
                onClick={() => setAuthMode(authMode === 'login' ? 'register' : 'login')}
                className="ml-2 font-bold text-indigo-600"
              >
                {authMode === 'login' ? 'Register' : 'Login'}
              </button>
            </p>
          </section>
        )}

        {page === 'bookings' && token && (
          <section>
            <h1 className="text-3xl font-extrabold text-slate-900">My Bookings</h1>
            <p className="mt-2 text-sm text-slate-500">
              View and manage your ticket reservations.
            </p>

            {bookings.length === 0 ? (
              <div className="mt-8 rounded-2xl border border-dashed border-slate-300 bg-white py-16 text-center">
                <p className="text-lg font-bold">No bookings yet</p>
                <p className="mt-2 text-sm text-slate-500">
                  Your reservations will appear here.
                </p>

                <button
                  onClick={() => changePage('events')}
                  className="mt-5 rounded-xl bg-indigo-600 px-5 py-3 font-bold text-white"
                >
                  Explore Events
                </button>
              </div>
            ) : (
              <div className="mt-7 space-y-4">
                {bookings.map((booking) => (
                  <article
                    key={booking.id}
                    className="flex flex-col justify-between gap-5 rounded-2xl border border-slate-200 bg-white p-6 shadow-sm md:flex-row md:items-center"
                  >
                    <div>
                      <h3 className="text-lg font-bold">{booking.event}</h3>
                      <p className="mt-2 text-sm text-slate-500">Event code: {booking.event_code}</p>
                      <p className="mt-1 text-sm text-slate-500">Tickets: {booking.tickets}</p>
                      <p className="mt-1 text-sm text-slate-500">Total: ₹{booking.total_price}</p>
                      <p className="mt-1 text-sm text-slate-500">
                        Booked: {new Date(booking.booked_at).toLocaleString()}
                      </p>
                    </div>

                    <div className="flex flex-wrap items-center gap-3">
                      <span className={`rounded-full px-4 py-2 text-xs font-bold ${
                        booking.status === 'confirmed'
                          ? 'bg-green-100 text-green-700'
                          : 'bg-slate-100 text-slate-600'
                      }`}>
                        {booking.status.toUpperCase()}
                      </span>

                      {booking.status === 'confirmed' && (
                        <button
                          onClick={() => cancelBooking(booking.id)}
                          className="rounded-xl border border-red-200 px-4 py-2 text-sm font-bold text-red-600 hover:bg-red-50"
                        >
                          Cancel Booking
                        </button>
                      )}
                    </div>
                  </article>
                ))}
              </div>
            )}
          </section>
        )}

        {page === 'admin' && token && user?.is_staff && (
          <section>
            <div className="flex flex-col justify-between gap-4 sm:flex-row sm:items-center">
              <div>
                <p className="text-sm font-bold uppercase tracking-wider text-indigo-600">
                  Administration
                </p>
                <h1 className="mt-1 text-3xl font-extrabold text-slate-900">
                  Event Management
                </h1>
                <p className="mt-2 text-sm text-slate-500">
                  Create, update, delete events and manage available seats.
                </p>
              </div>

              <button
                onClick={startCreateEvent}
                className="rounded-xl bg-indigo-600 px-5 py-3 font-bold text-white hover:bg-indigo-700"
              >
                + Create Event
              </button>
            </div>

            <div className="mt-7 rounded-2xl border border-slate-200 bg-white p-6 shadow-sm">
              <h2 className="text-xl font-bold">
                {editingEvent ? 'Update Event' : 'Create New Event'}
              </h2>

              <form onSubmit={saveEvent} className="mt-5 grid gap-4 sm:grid-cols-2">
                {[
                  ['event_code', 'Event code'],
                  ['name', 'Event name'],
                  ['venue', 'Venue'],
                  ['category', 'Category'],
                  ['ticket_price', 'Ticket price'],
                  ['total_seats', 'Total seats'],
                  ['available_seats', 'Available seats'],
                ].map(([field, label]) => (
                  <label key={field} className="text-sm font-semibold text-slate-600">
                    {label}

                    <input
                      className={`${inputStyle} mt-2`}
                      required
                      type={['ticket_price', 'total_seats', 'available_seats'].includes(field) ? 'number' : 'text'}
                      min={['ticket_price', 'total_seats', 'available_seats'].includes(field)
                        ? (field === 'ticket_price' ? '0' : '1')
                        : undefined}
                      step={field === 'ticket_price' ? '0.01' : '1'}
                      value={eventForm[field]}
                      onChange={(e) => setEventForm({ ...eventForm, [field]: e.target.value })}
                    />
                  </label>
                ))}

                <label className="text-sm font-semibold text-slate-600 sm:col-span-2">
                  Event date and time

                  <input
                    className={`${inputStyle} mt-2`}
                    type="datetime-local"
                    required
                    value={eventForm.event_date}
                    onChange={(e) => setEventForm({ ...eventForm, event_date: e.target.value })}
                  />
                </label>

                <div className="flex flex-wrap gap-3 sm:col-span-2">
                  <button
                    disabled={saving}
                    type="submit"
                    className="rounded-xl bg-indigo-600 px-6 py-3 font-bold text-white hover:bg-indigo-700 disabled:opacity-50"
                  >
                    {saving
                      ? 'Saving...'
                      : editingEvent
                        ? 'Save Changes'
                        : 'Create Event'}
                  </button>

                  {editingEvent !== null && (
                    <button
                      type="button"
                      onClick={startCreateEvent}
                      className="rounded-xl border border-slate-300 px-6 py-3 font-bold text-slate-600 hover:bg-slate-50"
                    >
                      Cancel Edit
                    </button>
                  )}
                </div>
              </form>
            </div>

            <div className="mt-8">
              <div className="flex items-center justify-between">
                <h2 className="text-xl font-bold text-slate-900">Manage Events</h2>

                <button
                  onClick={loadEvents}
                  className="rounded-lg border border-slate-300 px-4 py-2 text-sm font-semibold hover:bg-white"
                >
                  Refresh
                </button>
              </div>

              {events.length === 0 ? (
                <p className="mt-5 rounded-xl bg-white p-8 text-center text-slate-500">
                  No upcoming events to manage.
                </p>
              ) : (
                <div className="mt-4 space-y-4">
                  {events.map((event) => (
                    <article
                      key={event.id}
                      className="rounded-2xl border border-slate-200 bg-white p-5 shadow-sm"
                    >
                      <div className="flex flex-col justify-between gap-4 lg:flex-row lg:items-center">
                        <div>
                          <p className="text-xs font-bold uppercase tracking-wider text-indigo-600">
                            {event.event_code} · {event.category}
                          </p>

                          <h3 className="mt-1 text-lg font-bold text-slate-900">
                            {event.name}
                          </h3>

                          <p className="mt-1 text-sm text-slate-500">
                            {event.venue} · {new Date(event.event_date).toLocaleString()}
                          </p>

                          <p className="mt-2 text-sm text-slate-600">
                            ₹{event.ticket_price} · {event.available_seats} available / {event.total_seats} total seats
                          </p>
                        </div>

                        <div className="flex flex-wrap gap-2">
                          <button
                            onClick={() => startEditEvent(event)}
                            className="rounded-lg bg-amber-100 px-4 py-2 text-sm font-bold text-amber-800 hover:bg-amber-200"
                          >
                            Edit
                          </button>

                          <button
                            onClick={() => {
                              setSeatEvent(event)
                              setSeatCount(1)
                            }}
                            className="rounded-lg bg-green-100 px-4 py-2 text-sm font-bold text-green-800 hover:bg-green-200"
                          >
                            Add Seats
                          </button>

                          <button
                            onClick={() => deleteEvent(event)}
                            className="rounded-lg bg-red-100 px-4 py-2 text-sm font-bold text-red-700 hover:bg-red-200"
                          >
                            Delete
                          </button>
                        </div>
                      </div>
                    </article>
                  ))}
                </div>
              )}
            </div>
          </section>
        )}
      </main>

      <footer className="mt-16 border-t border-slate-200 bg-white">
        <div className="mx-auto flex max-w-7xl flex-col justify-between gap-2 px-5 py-7 text-sm text-slate-500 sm:flex-row">
          <p className="font-bold text-indigo-700">Evently</p>
          <p>Event Ticket Booking System</p>
          <p>© 2026 Evently. All rights reserved.</p>
        </div>
      </footer>

      {selectedEvent && token && (
        <div className="fixed inset-0 z-50 flex items-center justify-center bg-slate-950/60 p-4">
          <div className="w-full max-w-md rounded-3xl bg-white p-7 shadow-2xl">
            <div className="flex items-center justify-between">
              <h2 className="text-2xl font-extrabold">Book Tickets</h2>

              <button
                onClick={() => setSelectedEvent(null)}
                className="text-xl text-slate-400 hover:text-slate-900"
              >
                ✕
              </button>
            </div>

            <h3 className="mt-5 text-lg font-bold">{selectedEvent.name}</h3>
            <p className="mt-1 text-sm text-slate-500">{selectedEvent.venue}</p>

            <p className="mt-4 text-xl font-extrabold text-indigo-700">
              ₹{selectedEvent.ticket_price} per ticket
            </p>

            <label className="mt-6 block text-sm font-semibold">
              Number of tickets
            </label>

            <input
              type="number"
              min="1"
              max={selectedEvent.available_seats}
              value={ticketCount}
              onChange={(e) => setTicketCount(e.target.value)}
              className={`${inputStyle} mt-2`}
            />

            <p className="mt-4 text-sm text-slate-500">
              Total amount: ₹{(
                Number(selectedEvent.ticket_price) *
                Math.max(0, Number(ticketCount) || 0)
              ).toFixed(2)}
            </p>

            <button
              onClick={() => bookEvent(selectedEvent)}
              disabled={
                !Number.isInteger(Number(ticketCount)) ||
                Number(ticketCount) < 1 ||
                Number(ticketCount) > selectedEvent.available_seats
              }
              className="mt-6 w-full rounded-xl bg-indigo-600 py-3 font-bold text-white hover:bg-indigo-700 disabled:bg-slate-300"
            >
              Confirm Booking
            </button>
          </div>
        </div>
      )}

      {seatEvent && token && user?.is_staff && (
        <div className="fixed inset-0 z-50 flex items-center justify-center bg-slate-950/60 p-4">
          <div className="w-full max-w-md rounded-3xl bg-white p-7 shadow-2xl">
            <div className="flex items-center justify-between">
              <h2 className="text-xl font-extrabold">Add Seats</h2>

              <button
                onClick={() => setSeatEvent(null)}
                className="text-xl text-slate-400"
              >
                ✕
              </button>
            </div>

            <p className="mt-3 text-sm text-slate-500">{seatEvent.name}</p>

            <label className="mt-5 block text-sm font-semibold">
              Number of additional seats
            </label>

            <input
              type="number"
              min="1"
              step="1"
              value={seatCount}
              onChange={(e) => setSeatCount(e.target.value)}
              className={`${inputStyle} mt-2`}
            />

            <button
              onClick={addSeats}
              className="mt-5 w-full rounded-xl bg-green-600 py-3 font-bold text-white hover:bg-green-700"
            >
              Confirm Add Seats
            </button>
          </div>
        </div>
      )}
    </div>
  )
}

export default App
