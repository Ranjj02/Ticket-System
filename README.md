# 🎟️ Encore: Event Ticket Booking System

A full-stack event ticket booking app built as a TDD kata. Users register, browse and search upcoming events, book tickets and cancel bookings. Admins create, edit and delete events and add seats.

| Layer    | Tech |
|----------|------|
| Backend  | Python 3.11+, **FastAPI**, SQLAlchemy 2, **SQLite** (file-based; any SQLAlchemy URL works, e.g. PostgreSQL), JWT (PyJWT), bcrypt |
| Frontend | **React 19**, React Router 7, **Tailwind CSS 4**, Vite |
| Tests    | pytest + pytest-cov (backend), Vitest + Testing Library (frontend) |

![Events dashboard](docs/screenshots/02-events.png)

---

## Features

**Users**
- Register and log in (JWT bearer tokens, bcrypt-hashed passwords)
- Dashboard of upcoming events with category, venue, date, price and seats left
- Free-text search, category chips and advanced filters (venue, date range, price range)
- Book button opens a ticket picker with a live total. It is disabled when an event is **sold out** or has **already started**
- *My bookings* lists bookings, newest first, with a **Cancel** button only where cancellation is still allowed

**Admins**
- Create, edit and delete events, and add seats, all from the dashboard
- Duplicate event codes are rejected with a clear message

### Business rules (all enforced server-side and covered by tests)
| Rule | Implementation |
|------|----------------|
| Unique event code | Codes are trimmed and upper-cased, checked on create **and** update. Returns `409` naming the code. There is also a DB unique constraint. |
| Ticket count | Must be a JSON integer ≥ 1 (`0`, `-1`, `1.5`, `"2"`, `true`, `null` are rejected) and ≤ seats available. Seats never change on failure. |
| No overselling | Seats are decremented with a conditional `UPDATE … WHERE seats_available >= :n`, so concurrent bookings can't oversell. |
| No past events | Events whose start time has passed can't be booked (`400`). |
| Booking record | Stores user, event, tickets, `total_price` (price **at booking time** × tickets), `booked_at`, `status` (`confirmed`/`cancelled`). |
| Cancellation | Owner only (`403` for anyone else, including admins), before the event starts, never twice (`409`). Seats are returned. The status flip is a conditional `UPDATE`, so racing cancel requests can't double-refund seats. |

---

## Project structure

```
backend/
  app/
    main.py            # app factory, error handlers
    config.py          # Settings (env vars)
    database.py        # engine / session wiring
    models.py          # User, Event, Booking
    schemas.py         # Pydantic request/response contracts
    security.py        # bcrypt + JWT
    deps.py            # current-user / admin dependencies
    errors.py          # domain errors → HTTP status codes
    services/          # business rules (no HTTP knowledge)
    routers/           # thin HTTP layer
    seed.py            # demo data
  tests/               # pytest suite (one file per feature)
frontend/
  src/
    api/client.js      # fetch wrapper
    context/           # auth state
    components/        # EventCard, BookingModal, admin modals, …
    pages/             # Auth, Events, My bookings
    __tests__/         # Vitest specs
docs/
  screenshots/
  test-report/
prompts/               # AI chat history (see "My AI Usage")
```

Routers only parse HTTP and call a **service**. Services hold the business rules and raise domain errors (`NotFoundError`, `ConflictError`, …), and one exception handler maps those to status codes. That keeps each layer single-purpose and makes the rules easy to test.

---

## Running locally

### Prerequisites
- Python **3.11+**
- Node.js **20.19+** (or 22.12+) and npm

### 1. Backend (http://localhost:8000)

```bash
cd backend
python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements.txt

python -m app.seed                 # optional: demo admin, user and 9 events
uvicorn app.main:create_app --factory --reload --port 8000
```

Interactive API docs: **http://localhost:8000/docs**

**Demo accounts** (created by the seed script):

| Role  | Email               | Password  |
|-------|---------------------|-----------|
| Admin | `admin@example.com` | `admin123` |
| User  | `user@example.com`  | `user123`  |

**Environment variables** (all optional):

| Variable | Default | Purpose |
|----------|---------|---------|
| `DATABASE_URL` | `sqlite:///./event_booking.db` | Any SQLAlchemy URL |
| `SECRET_KEY` | dev value | **Set this in production.** Signs JWTs |
| `ADMIN_EMAILS` | `admin@example.com` | Comma-separated. Users registering with these emails become admins |
| `TOKEN_EXPIRE_MINUTES` | `1440` | JWT lifetime |
| `CORS_ORIGINS` | `http://localhost:5173` | Comma-separated allowed origins |

### 2. Frontend (http://localhost:5173)

```bash
cd frontend
npm install
npm run dev
```

In development, Vite proxies `/api` to `localhost:8000`. For a production build pointing at another host, set `VITE_API_URL` (see `frontend/.env.example`) and run `npm run build`.

### 3. Tests

```bash
cd backend  && pytest --cov=app        # 76 tests, 99% coverage
cd frontend && npm test                # 14 tests
```

The full output is in [`docs/test-report/TEST_REPORT.md`](docs/test-report/TEST_REPORT.md).

---

## API

All endpoints except register/login require `Authorization: Bearer <token>`.

| Method | Path | Who | Notes |
|--------|------|-----|-------|
| POST | `/api/auth/register` | anyone | `{name, email, password}` → `{access_token, user}` |
| POST | `/api/auth/login` | anyone | `{email, password}` → `{access_token, user}` |
| GET | `/api/auth/me` | user | current user |
| GET | `/api/events` | user | upcoming events, soonest first |
| GET | `/api/events/search` | user | `q, name, venue, category, date_from, date_to, min_price, max_price` |
| POST | `/api/events` | admin | create |
| PUT | `/api/events/:id` | admin | partial update |
| DELETE | `/api/events/:id` | admin | also deletes its bookings |
| POST | `/api/events/:id/add-seats` | admin | `{ "seats": 50 }` |
| POST | `/api/events/:id/book` | user | `{ "tickets": 2 }` |
| GET | `/api/bookings/me` | user | my bookings, newest first, with `can_cancel` |
| POST | `/api/bookings/:id/cancel` | booking owner | |

Errors always look like `{ "detail": "human readable message" }`.

Categories: `concert, conference, sports, theatre, comedy, festival, other`.

---

## Screenshots

| | |
|---|---|
| **Login**<br>![](docs/screenshots/01-login.png) | **Search & filters**<br>![](docs/screenshots/03-search.png) |
| **Booking modal**<br>![](docs/screenshots/04-book-modal.png) | **After booking (2 seats left → 1)**<br>![](docs/screenshots/05-after-booking.png) |
| **My bookings with cancel**<br>![](docs/screenshots/06-my-bookings.png) | **Admin dashboard**<br>![](docs/screenshots/07-admin.png) |
| **Duplicate event code rejected**<br>![](docs/screenshots/08-admin-duplicate-code.png) | **Mobile**<br>![](docs/screenshots/09-mobile.png) |

---

## Development process (TDD)

The backend was built feature by feature in **Red → Green → Refactor** steps, and the git log shows each one:

```
test(auth): add failing tests …          ← RED
feat(auth): implement …                  ← GREEN
test(events) / feat(events)
test(search) / feat(search)
test(bookings) / feat(bookings)          ← booking
test(bookings) / feat(bookings)          ← cancellation
test(bookings): expose double-refund …   ← RED found a race
refactor(bookings): conditional UPDATE   ← REFACTOR
```

Run `git log --oneline` to see the full history.

---

## My AI Usage

> ✏️ **Candidate: review and personalise this section before submitting.** It must truthfully describe how *you* used AI.

### Tools used
- **Claude (Anthropic)**, through the Claude app.

### How I used it
- I gave Claude the assessment PDF and asked it to build the project.
- Claude generated the backend (FastAPI app, models, services, routers), the pytest suite, the React/Tailwind frontend, the Vitest tests, the seed script, the screenshots and this README.
- It worked in Red-Green-Refactor order: it wrote each test file first, confirmed it failed, then implemented until it passed. While doing so it found a double-cancel race and fixed it with a conditional `UPDATE`.
- *(Add here what you did yourself: e.g. reviewed every file, ran the app, changed X, debugged Y, asked follow-up questions about Z.)*

Every commit that used AI carries a `Co-authored-by: Claude <claude@users.noreply.github.com>` trailer.

### Reflection
*(Write your own reflection: what AI sped up, where you had to check or correct it, what you learned, and what you'd do differently.)*

The full, unedited chat history is in [`prompts/`](prompts/).
