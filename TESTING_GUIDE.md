# Quick Test Guide

## Running Tests

### Run All Tests (Recommended)
```powershell
python -m unittest discover tests
```

**Expected Output:**
```
................................................................
----------------------------------------------------------------------
Ran 64 tests in 0.064s

OK
```

### Run Tests by Blueprint

#### Authentication Tests (12 tests)
```powershell
python tests/test_auth.py
```

#### Mechanics Tests (17 tests)
```powershell
python tests/test_mechanics.py
```

#### Customers Tests (17 tests)
```powershell
python tests/test_customers.py
```

#### Appointments Tests (18 tests)
```powershell
python tests/test_appointments.py
```

## Test Categories

### Authentication Tests
✅ Login with valid credentials
✅ Register new user
❌ Login with missing email
❌ Login with missing password
❌ Login with invalid credentials
❌ Login with non-existent user
❌ Register with missing fields
❌ Register with duplicate email
❌ Empty request bodies

### Mechanics Tests
✅ Get all mechanics
✅ Get mechanic by ID
✅ Create new mechanic
✅ Update mechanic
✅ Delete mechanic
❌ No authentication token
❌ Invalid authentication token
❌ Mechanic not found (404)
❌ Missing required fields
❌ No data provided for update
❌ Empty request bodies

### Customers Tests
✅ Get all customers
✅ Get customer by ID
✅ Create new customer
✅ Update customer
✅ Delete customer
❌ No authentication token
❌ Invalid authentication token
❌ Customer not found (404)
❌ Missing required fields
❌ No data provided for update
❌ Empty request bodies

### Appointments Tests
✅ Get all appointments
✅ Get appointment by ID
✅ Create new appointment
✅ Create with custom status
✅ Update appointment
✅ Delete appointment
❌ No authentication token
❌ Invalid authentication token
❌ Appointment not found (404)
❌ Missing required fields (5 different tests)
❌ No data provided for update
❌ Empty request bodies

## Testing the Live API

### 1. Start the Server
```powershell
python app.py
```

### 2. Test Authentication
```powershell
# Login
curl -X POST http://localhost:5000/api/auth/login `
  -H "Content-Type: application/json" `
  -d '{"email":"admin@example.com","password":"password123"}'
```

### 3. Use Token for Protected Endpoints
```powershell
# Replace <TOKEN> with the token from login response
curl -X GET http://localhost:5000/api/mechanics `
  -H "Authorization: Bearer <TOKEN>"
```

## Using Swagger UI for Testing

1. Start the server: `python app.py`
2. Open browser: http://localhost:5000/api/docs
3. Click on `/api/auth/login` endpoint
4. Click "Try it out"
5. Enter credentials:
   ```json
   {
     "email": "admin@example.com",
     "password": "password123"
   }
   ```
6. Click "Execute"
7. Copy the token from the response
8. Click "Authorize" button at the top
9. Enter: `Bearer <your-token>`
10. Now you can test all protected endpoints!

## Verifying Test Coverage

All endpoints are tested:
- ✅ 2 Authentication endpoints × 6 test cases = 12 tests
- ✅ 5 Mechanics endpoints × 3-4 test cases = 17 tests
- ✅ 5 Customers endpoints × 3-4 test cases = 17 tests
- ✅ 5 Appointments endpoints × 3-4 test cases = 18 tests
- **Total: 64 comprehensive tests**

## Test Success Criteria

✅ All 64 tests pass
✅ Positive tests verify successful operations
✅ Negative tests verify proper error handling
✅ Authentication is enforced
✅ Missing data is caught
✅ Invalid data is rejected
✅ Non-existent resources return 404
✅ Proper HTTP status codes returned
