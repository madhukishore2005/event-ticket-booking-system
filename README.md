# Event Ticket Booking System

A full-stack web application for managing events and booking tickets. Customers can browse upcoming events, register, log in, book tickets, view booking history, and cancel bookings. Administrators can manage events and ticket availability.

## Features

### Customer
- Customer registration and login using JWT authentication.
- Browse upcoming events.
- Search and filter events.
- Book tickets based on seat availability.
- View personal booking history.
- Cancel bookings subject to business rules.

### Administrator
- Create, update, and delete events.
- Add seats to existing events.
- Manage event information and ticket availability.
- Restricted administrative operations.

## Technology Stack

**Frontend:** React, Vite, Tailwind CSS, JavaScript

**Backend:** Python, Django, Django REST Framework, SimpleJWT

**Database:** PostgreSQL

**API Documentation:** Swagger / drf-spectacular

## Project Structure

```text
event-ticket-booking/
├── backend/
│   ├── accounts/
│   ├── bookings/
│   ├── events/
│   └── config/
├── frontend/
│   ├── src/
│   ├── public/
│   └── package.json
├── screenshots/
├── prompts/
├── test-reports/
└── README.md
```

## Prerequisites

- Python 3.11
- Node.js and npm
- PostgreSQL
- Git

## Backend Setup

```powershell
cd backend
..\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

Configure PostgreSQL credentials and Django SECRET_KEY in `backend/.env`.

Run migrations:

```powershell
python manage.py migrate
```

Create an administrator account:

```powershell
python manage.py createsuperuser
```

Start the backend:

```powershell
python manage.py runserver
```

Backend URL: http://127.0.0.1:8000/

## Frontend Setup

Open another terminal:

```powershell
cd frontend
npm install
npm run dev
```

Frontend URL: http://localhost:5173/

## API Documentation

Swagger: http://127.0.0.1:8000/api/docs/

## Testing

Backend tests:

```powershell
cd backend
python manage.py test
```

Frontend lint:

```powershell
cd frontend
npm run lint
```

Frontend production build:

```powershell
npm run build
```

Latest recorded backend test result: 45 tests passed.

## Business Rules

- Event codes must be unique.
- Ticket quantity must be a positive whole number.
- Bookings cannot exceed available seats.
- Past events cannot be booked.
- Customers can only view and cancel their own bookings.
- Bookings cannot be cancelled more than once.
- Eligible cancellations restore ticket availability.
- Booking records retain the ticket price at the time of booking.
- Events with associated bookings cannot be deleted.

## AI Usage

AI tools were used as development assistance for understanding requirements, debugging, code review, test guidance, and documentation preparation.

See `prompts/AI_CONVERSATION_HISTORY.md` for the conversation reference.

## Project Status

- Backend automated tests: 45 passed.
- Manual booking and cancellation testing: Completed.
- Frontend lint and production build: Previously passed; rerun before release.
