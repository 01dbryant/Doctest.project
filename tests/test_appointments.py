import unittest
import json
import sys
import os

# Add parent directory to path to import app modules
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from app import app
from auth_middleware import valid_tokens, generate_token
from blueprints.appointments import appointments_db

class TestAppointments(unittest.TestCase):
    """Test cases for appointments endpoints"""
    
    def setUp(self):
        """Set up test client and test data"""
        self.app = app
        self.client = self.app.test_client()
        self.app.testing = True
        
        # Clear tokens and reset database
        valid_tokens.clear()
        
        # Reset appointments database to initial state
        appointments_db.clear()
        appointments_db[1] = {'id': 1, 'customer_id': 1, 'mechanic_id': 1, 'date': '2024-01-15', 'time': '09:00', 'service': 'Oil Change', 'status': 'scheduled'}
        appointments_db[2] = {'id': 2, 'customer_id': 2, 'mechanic_id': 2, 'date': '2024-01-16', 'time': '14:00', 'service': 'Brake Inspection', 'status': 'scheduled'}
        
        # Generate valid token for authenticated requests
        self.token = generate_token(1)
        self.auth_header = {'Authorization': f'Bearer {self.token}'}
        
    def tearDown(self):
        """Clean up after tests"""
        valid_tokens.clear()
    
    # Positive Tests
    
    def test_get_all_appointments_success(self):
        """Test retrieving all appointments"""
        response = self.client.get(
            '/api/appointments',
            headers=self.auth_header
        )
        
        self.assertEqual(response.status_code, 200)
        data = json.loads(response.data)
        self.assertIn('appointments', data)
        self.assertEqual(len(data['appointments']), 2)
    
    def test_get_appointment_by_id_success(self):
        """Test retrieving a specific appointment by ID"""
        response = self.client.get(
            '/api/appointments/1',
            headers=self.auth_header
        )
        
        self.assertEqual(response.status_code, 200)
        data = json.loads(response.data)
        self.assertIn('appointment', data)
        self.assertEqual(data['appointment']['id'], 1)
        self.assertEqual(data['appointment']['service'], 'Oil Change')
        self.assertEqual(data['appointment']['status'], 'scheduled')
    
    def test_create_appointment_success(self):
        """Test creating a new appointment"""
        response = self.client.post(
            '/api/appointments',
            data=json.dumps({
                'customer_id': 3,
                'mechanic_id': 1,
                'date': '2024-01-20',
                'time': '10:00',
                'service': 'Engine Diagnostic'
            }),
            content_type='application/json',
            headers=self.auth_header
        )
        
        self.assertEqual(response.status_code, 201)
        data = json.loads(response.data)
        self.assertEqual(data['message'], 'Appointment created successfully')
        self.assertIn('appointment', data)
        self.assertEqual(data['appointment']['service'], 'Engine Diagnostic')
        self.assertEqual(data['appointment']['status'], 'scheduled')
        self.assertIn('id', data['appointment'])
    
    def test_create_appointment_with_status(self):
        """Test creating appointment with custom status"""
        response = self.client.post(
            '/api/appointments',
            data=json.dumps({
                'customer_id': 3,
                'mechanic_id': 1,
                'date': '2024-01-20',
                'time': '10:00',
                'service': 'Engine Diagnostic',
                'status': 'in-progress'
            }),
            content_type='application/json',
            headers=self.auth_header
        )
        
        self.assertEqual(response.status_code, 201)
        data = json.loads(response.data)
        self.assertEqual(data['appointment']['status'], 'in-progress')
    
    def test_update_appointment_success(self):
        """Test updating an existing appointment"""
        response = self.client.put(
            '/api/appointments/1',
            data=json.dumps({
                'time': '10:00',
                'status': 'completed'
            }),
            content_type='application/json',
            headers=self.auth_header
        )
        
        self.assertEqual(response.status_code, 200)
        data = json.loads(response.data)
        self.assertEqual(data['message'], 'Appointment updated successfully')
        self.assertEqual(data['appointment']['time'], '10:00')
        self.assertEqual(data['appointment']['status'], 'completed')
    
    def test_delete_appointment_success(self):
        """Test deleting an appointment"""
        response = self.client.delete(
            '/api/appointments/2',
            headers=self.auth_header
        )
        
        self.assertEqual(response.status_code, 200)
        data = json.loads(response.data)
        self.assertEqual(data['message'], 'Appointment deleted successfully')
        self.assertEqual(data['appointment']['id'], 2)
        
        # Verify appointment is deleted
        response = self.client.get(
            '/api/appointments/2',
            headers=self.auth_header
        )
        self.assertEqual(response.status_code, 404)
    
    # Negative Tests
    
    def test_get_all_appointments_no_token(self):
        """Test getting appointments without authentication token"""
        response = self.client.get('/api/appointments')
        
        self.assertEqual(response.status_code, 401)
        data = json.loads(response.data)
        self.assertEqual(data['message'], 'Token is missing')
    
    def test_get_all_appointments_invalid_token(self):
        """Test getting appointments with invalid token"""
        response = self.client.get(
            '/api/appointments',
            headers={'Authorization': 'Bearer invalidtoken123'}
        )
        
        self.assertEqual(response.status_code, 401)
        data = json.loads(response.data)
        self.assertEqual(data['message'], 'Invalid or expired token')
    
    def test_get_appointment_not_found(self):
        """Test retrieving a non-existent appointment"""
        response = self.client.get(
            '/api/appointments/999',
            headers=self.auth_header
        )
        
        self.assertEqual(response.status_code, 404)
        data = json.loads(response.data)
        self.assertEqual(data['message'], 'Appointment not found')
    
    def test_create_appointment_missing_customer_id(self):
        """Test creating appointment without customer_id"""
        response = self.client.post(
            '/api/appointments',
            data=json.dumps({
                'mechanic_id': 1,
                'date': '2024-01-20',
                'time': '10:00',
                'service': 'Engine Diagnostic'
            }),
            content_type='application/json',
            headers=self.auth_header
        )
        
        self.assertEqual(response.status_code, 400)
        data = json.loads(response.data)
        self.assertIn('Missing required fields', data['message'])
    
    def test_create_appointment_missing_mechanic_id(self):
        """Test creating appointment without mechanic_id"""
        response = self.client.post(
            '/api/appointments',
            data=json.dumps({
                'customer_id': 3,
                'date': '2024-01-20',
                'time': '10:00',
                'service': 'Engine Diagnostic'
            }),
            content_type='application/json',
            headers=self.auth_header
        )
        
        self.assertEqual(response.status_code, 400)
        data = json.loads(response.data)
        self.assertIn('Missing required fields', data['message'])
    
    def test_create_appointment_missing_date(self):
        """Test creating appointment without date"""
        response = self.client.post(
            '/api/appointments',
            data=json.dumps({
                'customer_id': 3,
                'mechanic_id': 1,
                'time': '10:00',
                'service': 'Engine Diagnostic'
            }),
            content_type='application/json',
            headers=self.auth_header
        )
        
        self.assertEqual(response.status_code, 400)
        data = json.loads(response.data)
        self.assertIn('Missing required fields', data['message'])
    
    def test_create_appointment_missing_time(self):
        """Test creating appointment without time"""
        response = self.client.post(
            '/api/appointments',
            data=json.dumps({
                'customer_id': 3,
                'mechanic_id': 1,
                'date': '2024-01-20',
                'service': 'Engine Diagnostic'
            }),
            content_type='application/json',
            headers=self.auth_header
        )
        
        self.assertEqual(response.status_code, 400)
        data = json.loads(response.data)
        self.assertIn('Missing required fields', data['message'])
    
    def test_create_appointment_missing_service(self):
        """Test creating appointment without service"""
        response = self.client.post(
            '/api/appointments',
            data=json.dumps({
                'customer_id': 3,
                'mechanic_id': 1,
                'date': '2024-01-20',
                'time': '10:00'
            }),
            content_type='application/json',
            headers=self.auth_header
        )
        
        self.assertEqual(response.status_code, 400)
        data = json.loads(response.data)
        self.assertIn('Missing required fields', data['message'])
    
    def test_update_appointment_not_found(self):
        """Test updating a non-existent appointment"""
        response = self.client.put(
            '/api/appointments/999',
            data=json.dumps({
                'status': 'completed'
            }),
            content_type='application/json',
            headers=self.auth_header
        )
        
        self.assertEqual(response.status_code, 404)
        data = json.loads(response.data)
        self.assertEqual(data['message'], 'Appointment not found')
    
    def test_update_appointment_no_data(self):
        """Test updating appointment with no data"""
        response = self.client.put(
            '/api/appointments/1',
            data=json.dumps({}),
            content_type='application/json',
            headers=self.auth_header
        )
        
        self.assertEqual(response.status_code, 400)
        data = json.loads(response.data)
        self.assertEqual(data['message'], 'No data provided')
    
    def test_delete_appointment_not_found(self):
        """Test deleting a non-existent appointment"""
        response = self.client.delete(
            '/api/appointments/999',
            headers=self.auth_header
        )
        
        self.assertEqual(response.status_code, 404)
        data = json.loads(response.data)
        self.assertEqual(data['message'], 'Appointment not found')
    
    def test_create_appointment_no_token(self):
        """Test creating appointment without authentication"""
        response = self.client.post(
            '/api/appointments',
            data=json.dumps({
                'customer_id': 3,
                'mechanic_id': 1,
                'date': '2024-01-20',
                'time': '10:00',
                'service': 'Engine Diagnostic'
            }),
            content_type='application/json'
        )
        
        self.assertEqual(response.status_code, 401)
        data = json.loads(response.data)
        self.assertEqual(data['message'], 'Token is missing')
    
    def test_create_appointment_empty_body(self):
        """Test creating appointment with empty request body"""
        response = self.client.post(
            '/api/appointments',
            data=json.dumps({}),
            content_type='application/json',
            headers=self.auth_header
        )
        
        self.assertEqual(response.status_code, 400)
        data = json.loads(response.data)
        self.assertIn('Missing required fields', data['message'])


if __name__ == '__main__':
    unittest.main()
