# Clinic Booking API POC

Minimal Flask + SQLite backend for a cosmetic clinic booking system. No ORM, no Marshmallow.

## Quick Start

### Prerequisites
- Python 3.11+

### Setup

1. **Create and activate virtual environment:**
```bash
python3 -m venv venv
source venv/bin/activate
```

2. **Install dependencies:**
```bash
pip install -r requirements.txt
```

3. **Run the app:**
```bash
python3 -m flask --app app.app run --port 5000
```

Server runs at `http://localhost:5000`.

## Testing the API

### Create a doctor
```bash
curl -X POST http://localhost:5000/doctors \
  -H "Content-Type: application/json" \
  -d '{"name": "Dr. Smith"}'
```

### Get all doctors
```bash
curl http://localhost:5000/doctors
```

### Create a treatment
```bash
curl -X POST http://localhost:5000/treatments \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Botox",
    "description": "Wrinkle reduction",
    "duration_minutes": 30,
    "price": 200.00
  }'
```

### Add availability slots
```bash
curl -X POST http://localhost:5000/availability \
  -H "Content-Type: application/json" \
  -d '{
    "doctor_id": 1,
    "date": "2026-04-01",
    "time_slots": ["09:00", "09:30", "10:00"]
  }'
```

### Create a booking
```bash
curl -X POST http://localhost:5000/bookings \
  -H "Content-Type: application/json" \
  -d '{
    "doctor_id": 1,
    "treatment_id": 1,
    "patient_name": "Jane Doe",
    "date": "2026-04-01",
    "time": "09:00"
  }'
```

### Cancel a booking
```bash
curl -X DELETE http://localhost:5000/bookings/1
```

## API Reference

See `.claude/skills/api-reference/SKILL.md` for full endpoint documentation.

Invoke with `/api-reference` in Claude Code.

## Project Structure

```
app/
├── app.py              # Flask entry point
├── db.py               # Database layer
├── routes/             # Route handlers
│   ├── doctors.py
│   ├── treatments.py
│   ├── availability.py
│   └── bookings.py
├── services/
│   └── booking_service.py  # Core booking logic
└── utils/
```

## Database

- **File:** `clinic.db` (SQLite)
- **Tables:** doctors, treatments, doctor_treatments, availability, bookings
- **Init:** Auto-creates tables and seeds with sample data on first run

## Booking Rules

When creating a booking, all of these are validated:
1. Doctor exists
2. Treatment exists
3. Doctor offers that treatment
4. Availability slot exists for that date/time
5. Slot is not already booked

If all pass, the booking is inserted and the availability slot is removed (atomic transaction).

On cancellation, the slot is restored to availability.

## Documentation

- **Spec & architecture:** `CLAUDE.md`
- **Implementation plan:** `.claude/plans/`
- **API reference:** `.claude/skills/api-reference/SKILL.md`

See `CLAUDE.md` for code principles and project scope.

## Stack

- Python 3.11+
- Flask 3.0+
- SQLite (built-in)
- No ORM, no query builders
