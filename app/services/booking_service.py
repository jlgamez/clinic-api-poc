from app.db import get_db


def create_booking(doctor_id, treatment_id, patient_name, date, time):
    db = get_db()

    doctor = db.execute('SELECT id FROM doctors WHERE id = ?', (doctor_id,)).fetchone()
    if not doctor:
        return {'error': 'Doctor not found'}, 404

    treatment = db.execute('SELECT id FROM treatments WHERE id = ?', (treatment_id,)).fetchone()
    if not treatment:
        return {'error': 'Treatment not found'}, 404

    link = db.execute(
        'SELECT 1 FROM doctor_treatments WHERE doctor_id = ? AND treatment_id = ?',
        (doctor_id, treatment_id)
    ).fetchone()
    if not link:
        return {'error': 'Doctor does not offer this treatment'}, 400

    slot = db.execute(
        'SELECT id FROM availability WHERE doctor_id = ? AND date = ? AND time = ?',
        (doctor_id, date, time)
    ).fetchone()
    if not slot:
        return {'error': 'Slot not available'}, 404

    existing = db.execute(
        'SELECT id FROM bookings WHERE doctor_id = ? AND date = ? AND time = ?',
        (doctor_id, date, time)
    ).fetchone()
    if existing:
        return {'error': 'Slot already booked'}, 409

    try:
        db.execute('BEGIN')
        cur = db.execute(
            'INSERT INTO bookings (doctor_id, treatment_id, patient_name, date, time) '
            'VALUES (?, ?, ?, ?, ?)',
            (doctor_id, treatment_id, patient_name, date, time)
        )
        booking_id = cur.lastrowid
        db.execute(
            'DELETE FROM availability WHERE doctor_id = ? AND date = ? AND time = ?',
            (doctor_id, date, time)
        )
        db.commit()
    except Exception:
        db.rollback()
        return {'error': 'Booking failed'}, 500

    return {
        'id': booking_id,
        'doctor_id': doctor_id,
        'treatment_id': treatment_id,
        'patient_name': patient_name,
        'date': date,
        'time': time
    }, 201


def delete_booking(booking_id):
    db = get_db()

    booking = db.execute('SELECT * FROM bookings WHERE id = ?', (booking_id,)).fetchone()
    if not booking:
        return {'error': 'Booking not found'}, 404

    try:
        db.execute('BEGIN')
        db.execute('DELETE FROM bookings WHERE id = ?', (booking_id,))
        db.execute(
            'INSERT OR IGNORE INTO availability (doctor_id, date, time) VALUES (?, ?, ?)',
            (booking['doctor_id'], booking['date'], booking['time'])
        )
        db.commit()
    except Exception:
        db.rollback()
        return {'error': 'Cancellation failed'}, 500

    return {'message': 'Booking cancelled', 'id': booking_id}, 200
