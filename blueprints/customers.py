from flask import Blueprint, request, jsonify
from auth_middleware import token_required

customers_bp = Blueprint('customers', __name__)

# Mock database
customers_db = {
    1: {'id': 1, 'name': 'Alice Williams', 'email': 'alice@example.com', 'phone': '555-0101', 'vehicle': 'Toyota Camry 2020'},
    2: {'id': 2, 'name': 'Bob Brown', 'email': 'bob@example.com', 'phone': '555-0102', 'vehicle': 'Honda Accord 2019'},
    3: {'id': 3, 'name': 'Carol Davis', 'email': 'carol@example.com', 'phone': '555-0103', 'vehicle': 'Ford F-150 2021'}
}

@customers_bp.route('', methods=['GET'])
@token_required
def get_customers(user_id):
    """Get all customers"""
    return jsonify({'customers': list(customers_db.values())}), 200

@customers_bp.route('/<int:customer_id>', methods=['GET'])
@token_required
def get_customer(user_id, customer_id):
    """Get a specific customer by ID"""
    customer = customers_db.get(customer_id)
    if not customer:
        return jsonify({'message': 'Customer not found'}), 404
    return jsonify({'customer': customer}), 200

@customers_bp.route('', methods=['POST'])
@token_required
def create_customer(user_id):
    """Create a new customer"""
    data = request.get_json()
    
    if not data or not all(k in data for k in ['name', 'email', 'phone', 'vehicle']):
        return jsonify({'message': 'Missing required fields: name, email, phone, vehicle'}), 400
    
    new_id = max(customers_db.keys()) + 1 if customers_db else 1
    new_customer = {
        'id': new_id,
        'name': data['name'],
        'email': data['email'],
        'phone': data['phone'],
        'vehicle': data['vehicle']
    }
    
    customers_db[new_id] = new_customer
    return jsonify({'message': 'Customer created successfully', 'customer': new_customer}), 201

@customers_bp.route('/<int:customer_id>', methods=['PUT'])
@token_required
def update_customer(user_id, customer_id):
    """Update an existing customer"""
    if customer_id not in customers_db:
        return jsonify({'message': 'Customer not found'}), 404
    
    data = request.get_json()
    if not data:
        return jsonify({'message': 'No data provided'}), 400
    
    customer = customers_db[customer_id]
    customer['name'] = data.get('name', customer['name'])
    customer['email'] = data.get('email', customer['email'])
    customer['phone'] = data.get('phone', customer['phone'])
    customer['vehicle'] = data.get('vehicle', customer['vehicle'])
    
    return jsonify({'message': 'Customer updated successfully', 'customer': customer}), 200

@customers_bp.route('/<int:customer_id>', methods=['DELETE'])
@token_required
def delete_customer(user_id, customer_id):
    """Delete a customer"""
    if customer_id not in customers_db:
        return jsonify({'message': 'Customer not found'}), 404
    
    deleted_customer = customers_db.pop(customer_id)
    return jsonify({'message': 'Customer deleted successfully', 'customer': deleted_customer}), 200
