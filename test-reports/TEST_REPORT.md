# Event Ticket Booking System – Test Report

## 1. Project Information

**Project:** Event Ticket Booking System  
**Backend:** Django REST Framework  
**Frontend:** React  
**Database:** PostgreSQL  
**Testing Type:** Automated and Manual Testing

## 2. Backend Automated Testing

**Testing Framework:** Django Test Framework

**Command Executed:**
```bash
python manage.py test
```

**Test Results:**

| Metric | Result |
|---|---:|
| Total Tests | 45 |
| Passed | 45 |
| Failed | 0 |
| Status | PASS |

## 3. Frontend Verification

**Commands:**
```bash
npm run lint
npm run build
```

Both commands completed successfully.

**Status:** PASS

## 4. Manual Functional Testing

| Test Scenario | Result |
|---|---|
| User registration | PASS |
| User login | PASS |
| Event listing | PASS |
| Event booking | PASS |
| Booking confirmation | PASS |
| My Bookings | PASS |
| Booking cancellation | PASS |
| Seat restoration after cancellation | PASS |
| Admin event management | PASS |
| Prevent deletion of events with existing bookings | PASS |

## 5. Conclusion

The backend automated test suite completed successfully with all 45 tests passing. Frontend linting and production build checks passed. The main customer and administrator workflows were also manually verified.

The application is ready for final review and submission.