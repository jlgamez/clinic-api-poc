from flask import Blueprint, jsonify, request

from app.db import execute_db, query_db

doctors_bp = Blueprint('doctors', __name__)


@doctors_bp.route('/doctors', methods=['GET'])
def get_doctors():
    treatment_id = request.args.get('treatment_id')
    if treatment_id:
        try:
            treatment_id = int(treatment_id)
        except ValueError:
            return jsonify({'error': 'treatment_id must be an integer'}), 400
        doctors = query_db(
            'SELECT d.* FROM doctors d '
            'JOIN doctor_treatments dt ON d.id = dt.doctor_id '
            'WHERE dt.treatment_id = ?',
            (treatment_id,)
        )
    else:
        doctors = query_db('SELECT * FROM doctors')
    return jsonify(doctors)


@doctors_bp.route('/doctors', methods=['POST'])
def create_doctor():
    data = request.get_json()
    if not data or not data.get('name'):
        return jsonify({'error': 'Name is required'}), 400

    doctor_id = execute_db(
        'INSERT INTO doctors (name) VALUES (?)',
        (data['name'],)
    )
    return jsonify({'id': doctor_id, 'name': data['name']}), 201
