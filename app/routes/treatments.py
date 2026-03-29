from flask import Blueprint, jsonify, request

from app.db import execute_db, query_db

treatments_bp = Blueprint('treatments', __name__)


@treatments_bp.route('/treatments', methods=['GET'])
def get_treatments():
    treatments = query_db('SELECT * FROM treatments')
    return jsonify(treatments)


@treatments_bp.route('/treatments', methods=['POST'])
def create_treatment():
    data = request.get_json()
    if not data:
        return jsonify({'error': 'Request body is required'}), 400

    name = data.get('name')
    duration_minutes = data.get('duration_minutes')
    price = data.get('price')
    description = data.get('description', '')

    if not name:
        return jsonify({'error': 'Name is required'}), 400
    if duration_minutes is None or not isinstance(duration_minutes, int) or duration_minutes <= 0:
        return jsonify({'error': 'duration_minutes must be a positive integer'}), 400
    if price is None or not isinstance(price, (int, float)) or price <= 0:
        return jsonify({'error': 'price must be a positive number'}), 400

    treatment_id = execute_db(
        'INSERT INTO treatments (name, description, duration_minutes, price) VALUES (?, ?, ?, ?)',
        (name, description, duration_minutes, price)
    )
    return jsonify({
        'id': treatment_id,
        'name': name,
        'description': description,
        'duration_minutes': duration_minutes,
        'price': price
    }), 201
