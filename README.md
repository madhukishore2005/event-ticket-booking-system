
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

**Frontend**
- React
- Vite
- Tailwind CSS
- JavaScript

**Backend**
- Python
- Django
- Django REST Framework
- SimpleJWT

**Database**
- PostgreSQL

**API Documentation**
- Swagger / drf-spectacular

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
└── README.md
```

## Prerequisites

- Python 3.11
- Node.js and npm
- PostgreSQL
- Git

## Backend Setup

Open a terminal:

```bash
cd backend
```

Activate the virtual environment in PowerShell:

```powershell
..\.venv\Scripts\Activate.ps1
```

Install dependencies:

```bash
pip install -r requirements.txt
```

Configure your PostgreSQL database credentials in the backend environment/settings.

Run migrations:

```bash
python manage.py migrate
```

Create an administrator account:

```bash
python manage.py createsuperuser
```

Start the backend:

```bash
python manage.py runserver
```

Backend URL:

http://127.0.0.1:8000/

## Frontend Setup

Open another terminal:

```bash
cd frontend
npm install
npm run dev
```

Frontend URL:

http://localhost:5173/

## API Documentation

Swagger documentation:

http://127.0.0.1:8000/api/docs/

## Testing

Backend tests:

```bash
cd backend
python manage.py test
```

**Latest backend test result:** 45 tests passed.

Frontend lint:

```bash
cd frontend
npm run lint
```

Frontend production build:

```bash
cd frontend
npm run build
```

Both frontend checks completed successfully.

## Business Rules

- Event codes must be unique.
- Ticket quantity must be a positive whole number.
- Bookings cannot exceed available seats.
- Past events cannot be booked.
- Customers can only view and cancel their own bookings.
- Bookings cannot be cancelled more than once.
- Eligible cancellations restore ticket availability.
- Booking records retain the ticket price at the time of booking.

## AI Usage

AI tools were used as development assistance for understanding requirements, debugging, code review, test guidance, and documentation preparation.

All generated or suggested code was reviewed, integrated, and tested as part of the project development process.

## Project Status

- Frontend lint: Passed
- Frontend production build: Passed
- Backend automated tests: 45 passed
- Manual booking and cancellation testing: Completed
