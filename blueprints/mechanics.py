from flask import Blueprint, request, jsonify
from auth_middleware import token_required

mechanics_bp = Blueprint('mechanics', __name__)

# Mock database
mechanics_db = {
    1: {'id': 1, 'name': 'John Smith', 'specialization': 'Engine Repair', 'years_experience': 10, 'hourly_rate': 75.00},
    2: {'id': 2, 'name': 'Jane Doe', 'specialization': 'Transmission', 'years_experience': 8, 'hourly_rate': 70.00},
    3: {'id': 3, 'name': 'Bob Johnson', 'specialization': 'Electrical Systems', 'years_experience': 5, 'hourly_rate': 65.00}
}

@mechanics_bp.route('', methods=['GET'])
@token_required
def get_mechanics(user_id):
    """Get all mechanics"""
    return jsonify({'mechanics': list(mechanics_db.values())}), 200

@mechanics_bp.route('/<int:mechanic_id>', methods=['GET'])
@token_required
def get_mechanic(user_id, mechanic_id):
    """Get a specific mechanic by ID"""
    mechanic = mechanics_db.get(mechanic_id)
    if not mechanic:
        return jsonify({'message': 'Mechanic not found'}), 404
    return jsonify({'mechanic': mechanic}), 200

@mechanics_bp.route('', methods=['POST'])
@token_required
def create_mechanic(user_id):
    """Create a new mechanic"""
    data = request.get_json()
    
    if not data or not all(k in data for k in ['name', 'specialization', 'years_experience', 'hourly_rate']):
        return jsonify({'message': 'Missing required fields: name, specialization, years_experience, hourly_rate'}), 400
    
    new_id = max(mechanics_db.keys()) + 1 if mechanics_db else 1
    new_mechanic = {
        'id': new_id,
        'name': data['name'],
        'specialization': data['specialization'],
        'years_experience': data['years_experience'],
        'hourly_rate': data['hourly_rate']
    }
    
    mechanics_db[new_id] = new_mechanic
    return jsonify({'message': 'Mechanic created successfully', 'mechanic': new_mechanic}), 201

@mechanics_bp.route('/<int:mechanic_id>', methods=['PUT'])
@token_required
def update_mechanic(user_id, mechanic_id):
    """Update an existing mechanic"""
    if mechanic_id not in mechanics_db:
        return jsonify({'message': 'Mechanic not found'}), 404
    
    data = request.get_json()
    if not data:
        return jsonify({'message': 'No data provided'}), 400
    
    mechanic = mechanics_db[mechanic_id]
    mechanic['name'] = data.get('name', mechanic['name'])
    mechanic['specialization'] = data.get('specialization', mechanic['specialization'])
    mechanic['years_experience'] = data.get('years_experience', mechanic['years_experience'])
    mechanic['hourly_rate'] = data.get('hourly_rate', mechanic['hourly_rate'])
    
    return jsonify({'message': 'Mechanic updated successfully', 'mechanic': mechanic}), 200

@mechanics_bp.route('/<int:mechanic_id>', methods=['DELETE'])
@token_required
def delete_mechanic(user_id, mechanic_id):
    """Delete a mechanic"""
    if mechanic_id not in mechanics_db:
        return jsonify({'message': 'Mechanic not found'}), 404
    
    deleted_mechanic = mechanics_db.pop(mechanic_id)
    return jsonify({'message': 'Mechanic deleted successfully', 'mechanic': deleted_mechanic}), 200
