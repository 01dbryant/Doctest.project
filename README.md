# Auto Repair Shop API

Flask REST API for managing auto repair shop operations with Swagger documentation and unit tests.

## Quick Start

### Installation
```powershell
pip install -r requirements.txt
```

### Run Application
```powershell
python app.py
```
- API: http://localhost:5000
- Swagger Docs: http://localhost:5000/api/docs

### Run Tests
```powershell
python -m unittest discover tests
```

## API Endpoints

### Authentication
- `POST /api/auth/login` - Login
- `POST /api/auth/register` - Register

### Mechanics (Token Required)
- `GET /api/mechanics` - List all
- `GET /api/mechanics/<id>` - Get by ID
- `POST /api/mechanics` - Create
- `PUT /api/mechanics/<id>` - Update
- `DELETE /api/mechanics/<id>` - Delete

### Customers (Token Required)
- `GET /api/customers` - List all
- `GET /api/customers/<id>` - Get by ID
- `POST /api/customers` - Create
- `PUT /api/customers/<id>` - Update
- `DELETE /api/customers/<id>` - Delete

### Appointments (Token Required)
- `GET /api/appointments` - List all
- `GET /api/appointments/<id>` - Get by ID
- `POST /api/appointments` - Create
- `PUT /api/appointments/<id>` - Update
- `DELETE /api/appointments/<id>` - Delete

## Authentication

Login to get a token:
```json
POST /api/auth/login
{
  "email": "admin@example.com",
  "password": "password123"
}
```

Use token in headers:
```
Authorization: Bearer <your-token>
```

**Test Users:**
- admin@example.com / password123
- mechanic@example.com / mechanic123

## Documentation

Full interactive documentation at: http://localhost:5000/api/docs

- All endpoints documented with examples
- Try endpoints directly in browser
- Request/response schemas
- Authentication support

## Testing

**64 tests** covering all endpoints with positive and negative cases.

Run all tests:
```powershell
python -m unittest discover tests
```

Run specific tests:
```powershell
python -m unittest tests.test_auth
python -m unittest tests.test_mechanics
python -m unittest tests.test_customers
python -m unittest tests.test_appointments
```
