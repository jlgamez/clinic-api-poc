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

    base_query = (
        'SELECT d.id, d.name, GROUP_CONCAT(dt.treatment_id) as treatment_ids '
        'FROM doctors d '
        'LEFT JOIN doctor_treatments dt ON d.id = dt.doctor_id '
    )

    if treatment_id:
        rows = query_db(base_query + 'WHERE dt.treatment_id = ? GROUP BY d.id', (treatment_id,))
    else:
        rows = query_db(base_query + 'GROUP BY d.id')

    for row in rows:
        raw = row.get('treatment_ids')
        row['treatment_ids'] = [int(x) for x in raw.split(',')] if raw else []

    return jsonify(rows)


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
