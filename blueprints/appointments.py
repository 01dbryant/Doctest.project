from flask import Blueprint, request, jsonify
from auth_middleware import token_required
from datetime import datetime

appointments_bp = Blueprint('appointments', __name__)

# Mock database
appointments_db = {
    1: {'id': 1, 'customer_id': 1, 'mechanic_id': 1, 'date': '2024-01-15', 'time': '09:00', 'service': 'Oil Change', 'status': 'scheduled'},
    2: {'id': 2, 'customer_id': 2, 'mechanic_id': 2, 'date': '2024-01-16', 'time': '14:00', 'service': 'Brake Inspection', 'status': 'scheduled'},
    3: {'id': 3, 'customer_id': 3, 'mechanic_id': 1, 'date': '2024-01-17', 'time': '10:00', 'service': 'Engine Diagnostic', 'status': 'completed'}
}

@appointments_bp.route('', methods=['GET'])
@token_required
def get_appointments(user_id):
    """Get all appointments"""
    return jsonify({'appointments': list(appointments_db.values())}), 200

@appointments_bp.route('/<int:appointment_id>', methods=['GET'])
@token_required
def get_appointment(user_id, appointment_id):
    """Get a specific appointment by ID"""
    appointment = appointments_db.get(appointment_id)
    if not appointment:
        return jsonify({'message': 'Appointment not found'}), 404
    return jsonify({'appointment': appointment}), 200

@appointments_bp.route('', methods=['POST'])
@token_required
def create_appointment(user_id):
    """Create a new appointment"""
    data = request.get_json()
    
    required_fields = ['customer_id', 'mechanic_id', 'date', 'time', 'service']
    if not data or not all(k in data for k in required_fields):
        return jsonify({'message': f'Missing required fields: {", ".join(required_fields)}'}), 400
    
    new_id = max(appointments_db.keys()) + 1 if appointments_db else 1
    new_appointment = {
        'id': new_id,
        'customer_id': data['customer_id'],
        'mechanic_id': data['mechanic_id'],
        'date': data['date'],
        'time': data['time'],
        'service': data['service'],
        'status': data.get('status', 'scheduled')
    }
    
    appointments_db[new_id] = new_appointment
    return jsonify({'message': 'Appointment created successfully', 'appointment': new_appointment}), 201

@appointments_bp.route('/<int:appointment_id>', methods=['PUT'])
@token_required
def update_appointment(user_id, appointment_id):
    """Update an existing appointment"""
    if appointment_id not in appointments_db:
        return jsonify({'message': 'Appointment not found'}), 404
    
    data = request.get_json()
    if not data:
        return jsonify({'message': 'No data provided'}), 400
    
    appointment = appointments_db[appointment_id]
    appointment['customer_id'] = data.get('customer_id', appointment['customer_id'])
    appointment['mechanic_id'] = data.get('mechanic_id', appointment['mechanic_id'])
    appointment['date'] = data.get('date', appointment['date'])
    appointment['time'] = data.get('time', appointment['time'])
    appointment['service'] = data.get('service', appointment['service'])
    appointment['status'] = data.get('status', appointment['status'])
    
    return jsonify({'message': 'Appointment updated successfully', 'appointment': appointment}), 200

@appointments_bp.route('/<int:appointment_id>', methods=['DELETE'])
@token_required
def delete_appointment(user_id, appointment_id):
    """Delete an appointment"""
    if appointment_id not in appointments_db:
        return jsonify({'message': 'Appointment not found'}), 404
    
    deleted_appointment = appointments_db.pop(appointment_id)
    return jsonify({'message': 'Appointment deleted successfully', 'appointment': deleted_appointment}), 200
