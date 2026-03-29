---
name: api-reference
description: Complete API reference for the Clinic Booking API. Lists all endpoints, request/response shapes, status codes, and business rules. Load when working on routes, services, or debugging API behavior.
user-invocable: true
---

# Clinic Booking API Reference

## Doctors

### GET /doctors
Returns all doctors, optionally filtered by treatment.

**Query params** (optional):
- `treatment_id` (int) — filter to doctors who offer this treatment

**Response** `200`:
```json
[
  {"id": 1, "name": "Dr. Smith", "treatment_ids": [1, 2, 4]},
  {"id": 2, "name": "Dr. Lee", "treatment_ids": [3, 4, 5]}
]
```

**Errors**:
- `400` — `{"error": "treatment_id must be an integer"}`

**Examples**:
- `GET /doctors` — all doctors
- `GET /doctors?treatment_id=1` — doctors offering treatment id 1

### POST /doctors
Creates a new doctor.

**Request body**:
```json
{"name": "Dr. New"}
```

**Response** `201`:
```json
{"id": 3, "name": "Dr. New"}
```

**Errors**:
- `400` — `{"error": "Name is required"}`

---

## Treatments

### GET /treatments
Returns all treatments.

**Response** `200`:
```json
[
  {
    "id": 1,
    "name": "Botox",
    "description": "Botulinum toxin injection for wrinkle reduction",
    "duration_minutes": 30,
    "price": 200.0
  }
]
```

### POST /treatments
Creates a new treatment.

**Request body**:
```json
{
  "name": "Microneedling",
  "description": "Collagen induction therapy",
  "duration_minutes": 40,
  "price": 180.00
}
```
`description` is optional.

**Response** `201`: created treatment object with `id`.

**Errors**:
- `400` — `Name is required`, `duration_minutes must be a positive integer`, `price must be a positive number`

---

## Availability

### GET /availability
Returns available slots for a doctor on a date.

**Query params** (all optional):
- `doctor_id` (int) — filter by doctor
- `date` (YYYY-MM-DD) — filter by date

**Response** `200`:
```json
[
  {"id": 1, "doctor_id": 1, "date": "2026-04-01", "time": "09:00"},
  {"id": 2, "doctor_id": 1, "date": "2026-04-01", "time": "09:30"}
]
```

**Examples**:
- `GET /availability` — all slots for all doctors
- `GET /availability?doctor_id=1` — all slots for doctor 1
- `GET /availability?date=2026-04-01` — all slots on that date
- `GET /availability?doctor_id=1&date=2026-04-01` — slots for doctor 1 on that date

### POST /availability
Creates availability slots for a doctor. Silently skips duplicates.

**Request body**:
```json
{
  "doctor_id": 1,
  "date": "2026-04-01",
  "time_slots": ["09:00", "09:30", "10:00"]
}
```

**Response** `201`: array of created slot objects.

**Errors**:
- `400` — missing fields or `time_slots` not an array
- `404` — `{"error": "Doctor not found"}`

---

## Bookings

### POST /bookings
Creates a booking. This is the core endpoint with full business rule enforcement.

**Request body**:
```json
{
  "doctor_id": 1,
  "treatment_id": 1,
  "patient_name": "Jane Doe",
  "date": "2026-04-01",
  "time": "09:00"
}
```
All fields required.

**Response** `201`:
```json
{
  "id": 1,
  "doctor_id": 1,
  "treatment_id": 1,
  "patient_name": "Jane Doe",
  "date": "2026-04-01",
  "time": "09:00"
}
```

**Validation rules** (checked in order by `services/booking_service.py`):
1. Doctor exists → `404 Doctor not found`
2. Treatment exists → `404 Treatment not found`
3. Doctor offers treatment (via `doctor_treatments`) → `400 Doctor does not offer this treatment`
4. Slot exists in `availability` → `404 Slot not available`
5. Slot not already in `bookings` → `409 Slot already booked`
6. Atomic: INSERT booking + DELETE availability slot

**Note**: If a slot was already booked, step 4 catches it (slot removed from availability), returning 404 rather than 409. The 409 only fires if a booking row exists but the availability slot wasn't cleaned up.

### DELETE /bookings/<id>
Cancels a booking and restores the availability slot.

**Response** `200`:
```json
{"message": "Booking cancelled", "id": 1}
```

**Errors**:
- `404` — `{"error": "Booking not found"}`

**Side effect**: Restores the doctor's availability slot for that date/time (INSERT OR IGNORE).

---

## Seed Data

On first startup (when `doctors` table is empty):
- **Doctors**: Dr. Smith (id=1), Dr. Lee (id=2)
- **Treatments**:
  1. Botox Injection (30min, €250)
  2. Dermal Fillers (45min, €350)
  3. Laser Hair Removal (60min, €120)
  4. Chemical Peel (45min, €150)
  5. Microdermabrasion (30min, €90)
- **Specialties**: Smith → 1, 2, 4; Lee → 3, 4, 5
- **Availability**: Both doctors have slots at 09:00, 09:30, 10:00, 10:30, 11:00 on 2026-04-01
