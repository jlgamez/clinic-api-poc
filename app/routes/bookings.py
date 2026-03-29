from flask import Blueprint, jsonify, request

from app.services.booking_service import create_booking, delete_booking

bookings_bp = Blueprint('bookings', __name__)


@bookings_bp.route('/bookings', methods=['POST'])
def book():
    data = request.get_json()
    if not data:
        return jsonify({'error': 'Request body is required'}), 400

    required = ['doctor_id', 'treatment_id', 'patient_name', 'date', 'time']
    for field in required:
        if not data.get(field):
            return jsonify({'error': f'{field} is required'}), 400

    result, status = create_booking(
        data['doctor_id'],
        data['treatment_id'],
        data['patient_name'],
        data['date'],
        data['time']
    )
    return jsonify(result), status


@bookings_bp.route('/bookings/<int:booking_id>', methods=['DELETE'])
def cancel(booking_id):
    result, status = delete_booking(booking_id)
    return jsonify(result), status
