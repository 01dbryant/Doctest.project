from flask import Blueprint, request, jsonify
from auth_middleware import generate_token

auth_bp = Blueprint('auth', __name__)

# Mock user database
users_db = {
    'admin@example.com': {'id': 1, 'password': 'password123', 'name': 'Admin User'},
    'mechanic@example.com': {'id': 2, 'password': 'mechanic123', 'name': 'John Mechanic'}
}

@auth_bp.route('/login', methods=['POST'])
def login():
    """Login endpoint to authenticate users and return token"""
    data = request.get_json()
    
    if not data or not data.get('email') or not data.get('password'):
        return jsonify({'message': 'Email and password are required'}), 400
    
    email = data.get('email')
    password = data.get('password')
    
    user = users_db.get(email)
    if not user or user['password'] != password:
        return jsonify({'message': 'Invalid credentials'}), 401
    
    token = generate_token(user['id'])
    
    return jsonify({
        'message': 'Login successful',
        'token': token,
        'user': {
            'id': user['id'],
            'name': user['name'],
            'email': email
        }
    }), 200

@auth_bp.route('/register', methods=['POST'])
def register():
    """Register a new user"""
    data = request.get_json()
    
    if not data or not data.get('email') or not data.get('password') or not data.get('name'):
        return jsonify({'message': 'Email, password, and name are required'}), 400
    
    email = data.get('email')
    
    if email in users_db:
        return jsonify({'message': 'User already exists'}), 409
    
    new_user_id = len(users_db) + 1
    users_db[email] = {
        'id': new_user_id,
        'password': data.get('password'),
        'name': data.get('name')
    }
    
    token = generate_token(new_user_id)
    
    return jsonify({
        'message': 'Registration successful',
        'token': token,
        'user': {
            'id': new_user_id,
            'name': data.get('name'),
            'email': email
        }
    }), 201
