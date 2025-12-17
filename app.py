from flask import Flask, jsonify
from flask_swagger_ui import get_swaggerui_blueprint
from blueprints.mechanics import mechanics_bp
from blueprints.customers import customers_bp
from blueprints.appointments import appointments_bp
from blueprints.auth import auth_bp
import json

app = Flask(__name__)
app.config['SECRET_KEY'] = 'your-secret-key-here'

# Register blueprints
app.register_blueprint(auth_bp, url_prefix='/api/auth')
app.register_blueprint(mechanics_bp, url_prefix='/api/mechanics')
app.register_blueprint(customers_bp, url_prefix='/api/customers')
app.register_blueprint(appointments_bp, url_prefix='/api/appointments')

# Swagger UI configuration
SWAGGER_URL = '/api/docs'
API_URL = '/static/swagger.json'

swaggerui_blueprint = get_swaggerui_blueprint(
    SWAGGER_URL,
    API_URL,
    config={
        'app_name': "Auto Repair Shop API"
    }
)

app.register_blueprint(swaggerui_blueprint, url_prefix=SWAGGER_URL)

@app.route('/static/swagger.json')
def swagger_spec():
    with open('swagger.json', 'r') as f:
        return jsonify(json.load(f))

@app.route('/')
def index():
    return jsonify({
        'message': 'Welcome to Auto Repair Shop API',
        'documentation': '/api/docs'
    })

if __name__ == '__main__':
    app.run(debug=True, port=5000)
