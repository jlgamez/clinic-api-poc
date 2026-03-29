# Clinic Booking API POC

**When explaining anything about this project — code or product — be extremely brief and clear. No fluff, no preamble.**

Minimal Flask + SQLite backend for a cosmetic clinic. No ORM, no Marshmallow.

## Project Structure

```
/app
├── app.py
├── db.py
├── routes/
│   ├── doctors.py
│   ├── treatments.py
│   ├── availability.py
│   └── bookings.py
├── services/
│   └── booking_service.py
└── utils/
```

## Tech Stack

- Python 3.11+, Flask, SQLite via built-in `sqlite3`
- No ORM, no Marshmallow, no unnecessary dependencies

## Running Locally

```bash
python app.py
```

## Data Models

### Doctor
| Field | Type |
|-------|------|
| id | int |
| name | string |

### Treatment
| Field | Type |
|-------|------|
| id | int |
| name | string |
| description | string |
| duration_minutes | int |
| price | float |

### Doctor_Treatments (many-to-many)
| Field | Type |
|-------|------|
| doctor_id | int |
| treatment_id | int |

### Availability (each row = one slot)
| Field | Type |
|-------|------|
| id | int |
| doctor_id | int |
| date | YYYY-MM-DD |
| time | HH:MM |

### Booking
| Field | Type |
|-------|------|
| id | int |
| doctor_id | int |
| treatment_id | int |
| patient_name | string |
| date | YYYY-MM-DD |
| time | HH:MM |

## Database

Single file: `clinic.db` — Tables: `doctors`, `treatments`, `doctor_treatments`, `availability`, `bookings`

`db.py` responsibilities: create connection, initialize tables (`CREATE TABLE IF NOT EXISTS`), provide helper query functions.

## API Endpoints

### Doctors
- `GET /doctors`
- `POST /doctors`

### Treatments
- `GET /treatments`
- `POST /treatments`

### Availability
- `GET /availability?doctor_id=&date=` — returns available slots
- `POST /availability` — body: `{ "doctor_id": 1, "date": "2026-04-01", "time_slots": ["09:00", "09:30"] }`

### Bookings
- `POST /bookings` — body: `{ "doctor_id": 1, "treatment_id": 2, "patient_name": "John Doe", "date": "2026-04-01", "time": "09:00" }`
- `DELETE /bookings/{id}`

## Booking Business Logic (CRITICAL)

**All booking logic lives in `services/booking_service.py`.** Route handlers must not contain booking rules.

Rules enforced on `POST /bookings`:
1. Doctor exists
2. Treatment exists
3. Doctor offers that treatment (check `doctor_treatments`)
4. Slot exists in `availability` for that doctor/date/time
5. Slot is not already booked
6. If all pass: insert booking AND delete the availability slot (atomic)

## Error Responses

```json
{ "error": "Slot already booked" }
```

- `400` — invalid input
- `404` — not found
- `409` — conflict (already booked)

## Code Principles

- Functions stay small
- No hidden magic, no unnecessary abstractions
- SQL queries are explicit — no query builders
- Business logic isolated from route handlers

## Seed Data (on startup)

- 2 doctors, 3 treatments, sample availability slots

## Out of Scope

Auth, payments, notifications, UI, complex scheduling, external integrations.

## Stretch Goals (optional)

- Basic logging
- Simple filtering by doctor/treatment

## API Reference

Full endpoint documentation with request/response shapes, status codes, and business rules lives in the `/api-reference` skill (`.claude/skills/api-reference/SKILL.md`).

**Whenever the API layer changes (routes, request/response shapes, status codes, validation rules), check and update the API reference skill to keep it in sync with actual code behavior.**
