from flask import Blueprint, jsonify, request

from app.db import execute_db, query_db

availability_bp = Blueprint('availability', __name__)


@availability_bp.route('/availability', methods=['GET'])
def get_availability():
    doctor_id = request.args.get('doctor_id')
    date = request.args.get('date')

    query = 'SELECT * FROM availability'
    args = []
    filters = []

    if doctor_id:
        filters.append('doctor_id = ?')
        args.append(doctor_id)
    if date:
        filters.append('date = ?')
        args.append(date)
    if filters:
        query += ' WHERE ' + ' AND '.join(filters)

    slots = query_db(query, args)
    return jsonify(slots)


@availability_bp.route('/availability', methods=['POST'])
def create_availability():
    data = request.get_json()
    if not data:
        return jsonify({'error': 'Request body is required'}), 400

    doctor_id = data.get('doctor_id')
    date = data.get('date')
    time_slots = data.get('time_slots')

    if not doctor_id or not date or not time_slots:
        return jsonify({'error': 'doctor_id, date, and time_slots are required'}), 400

    if not isinstance(time_slots, list):
        return jsonify({'error': 'time_slots must be an array'}), 400

    doctor = query_db('SELECT id FROM doctors WHERE id = ?', (doctor_id,), one=True)
    if not doctor:
        return jsonify({'error': 'Doctor not found'}), 404

    created = []
    for time_slot in time_slots:
        try:
            slot_id = execute_db(
                'INSERT INTO availability (doctor_id, date, time) VALUES (?, ?, ?)',
                (doctor_id, date, time_slot)
            )
            created.append({'id': slot_id, 'doctor_id': doctor_id, 'date': date, 'time': time_slot})
        except Exception:
            # Skip duplicates (UNIQUE constraint)
            pass

    return jsonify(created), 201
