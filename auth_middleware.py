from functools import wraps
from flask import request, jsonify

# Simple token storage (in production, use a proper database)
valid_tokens = {}

def generate_token(user_id):
    """Generate a simple token for demonstration"""
    import secrets
    token = secrets.token_hex(32)
    valid_tokens[token] = user_id
    return token

def validate_token(token):
    """Validate token and return user_id"""
    return valid_tokens.get(token)

def token_required(f):
    """Decorator to require authentication token"""
    @wraps(f)
    def decorated(*args, **kwargs):
        token = None
        
        # Get token from header
        if 'Authorization' in request.headers:
            auth_header = request.headers['Authorization']
            try:
                token = auth_header.split(" ")[1]  # Bearer <token>
            except IndexError:
                return jsonify({'message': 'Invalid token format'}), 401
        
        if not token:
            return jsonify({'message': 'Token is missing'}), 401
        
        user_id = validate_token(token)
        if not user_id:
            return jsonify({'message': 'Invalid or expired token'}), 401
        
        return f(user_id=user_id, *args, **kwargs)
    
    return decorated
