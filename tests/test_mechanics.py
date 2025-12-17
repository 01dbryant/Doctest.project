import unittest
import json
import sys
import os

# Add parent directory to path to import app modules
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from app import app
from auth_middleware import valid_tokens, generate_token
from blueprints.mechanics import mechanics_db

class TestMechanics(unittest.TestCase):
    """Test cases for mechanics endpoints"""
    
    def setUp(self):
        """Set up test client and test data"""
        self.app = app
        self.client = self.app.test_client()
        self.app.testing = True
        
        # Clear tokens and reset database
        valid_tokens.clear()
        
        # Reset mechanics database to initial state
        mechanics_db.clear()
        mechanics_db[1] = {'id': 1, 'name': 'John Smith', 'specialization': 'Engine Repair', 'years_experience': 10, 'hourly_rate': 75.00}
        mechanics_db[2] = {'id': 2, 'name': 'Jane Doe', 'specialization': 'Transmission', 'years_experience': 8, 'hourly_rate': 70.00}
        
        # Generate valid token for authenticated requests
        self.token = generate_token(1)
        self.auth_header = {'Authorization': f'Bearer {self.token}'}
        
    def tearDown(self):
        """Clean up after tests"""
        valid_tokens.clear()
    
    # Positive Tests
    
    def test_get_all_mechanics_success(self):
        """Test retrieving all mechanics"""
        response = self.client.get(
            '/api/mechanics',
            headers=self.auth_header
        )
        
        self.assertEqual(response.status_code, 200)
        data = json.loads(response.data)
        self.assertIn('mechanics', data)
        self.assertEqual(len(data['mechanics']), 2)
    
    def test_get_mechanic_by_id_success(self):
        """Test retrieving a specific mechanic by ID"""
        response = self.client.get(
            '/api/mechanics/1',
            headers=self.auth_header
        )
        
        self.assertEqual(response.status_code, 200)
        data = json.loads(response.data)
        self.assertIn('mechanic', data)
        self.assertEqual(data['mechanic']['id'], 1)
        self.assertEqual(data['mechanic']['name'], 'John Smith')
    
    def test_create_mechanic_success(self):
        """Test creating a new mechanic"""
        response = self.client.post(
            '/api/mechanics',
            data=json.dumps({
                'name': 'Bob Johnson',
                'specialization': 'Electrical Systems',
                'years_experience': 5,
                'hourly_rate': 65.00
            }),
            content_type='application/json',
            headers=self.auth_header
        )
        
        self.assertEqual(response.status_code, 201)
        data = json.loads(response.data)
        self.assertEqual(data['message'], 'Mechanic created successfully')
        self.assertIn('mechanic', data)
        self.assertEqual(data['mechanic']['name'], 'Bob Johnson')
        self.assertIn('id', data['mechanic'])
    
    def test_update_mechanic_success(self):
        """Test updating an existing mechanic"""
        response = self.client.put(
            '/api/mechanics/1',
            data=json.dumps({
                'name': 'John Smith Sr.',
                'hourly_rate': 80.00
            }),
            content_type='application/json',
            headers=self.auth_header
        )
        
        self.assertEqual(response.status_code, 200)
        data = json.loads(response.data)
        self.assertEqual(data['message'], 'Mechanic updated successfully')
        self.assertEqual(data['mechanic']['name'], 'John Smith Sr.')
        self.assertEqual(data['mechanic']['hourly_rate'], 80.00)
    
    def test_delete_mechanic_success(self):
        """Test deleting a mechanic"""
        response = self.client.delete(
            '/api/mechanics/2',
            headers=self.auth_header
        )
        
        self.assertEqual(response.status_code, 200)
        data = json.loads(response.data)
        self.assertEqual(data['message'], 'Mechanic deleted successfully')
        self.assertEqual(data['mechanic']['id'], 2)
        
        # Verify mechanic is deleted
        response = self.client.get(
            '/api/mechanics/2',
            headers=self.auth_header
        )
        self.assertEqual(response.status_code, 404)
    
    # Negative Tests
    
    def test_get_all_mechanics_no_token(self):
        """Test getting mechanics without authentication token"""
        response = self.client.get('/api/mechanics')
        
        self.assertEqual(response.status_code, 401)
        data = json.loads(response.data)
        self.assertEqual(data['message'], 'Token is missing')
    
    def test_get_all_mechanics_invalid_token(self):
        """Test getting mechanics with invalid token"""
        response = self.client.get(
            '/api/mechanics',
            headers={'Authorization': 'Bearer invalidtoken123'}
        )
        
        self.assertEqual(response.status_code, 401)
        data = json.loads(response.data)
        self.assertEqual(data['message'], 'Invalid or expired token')
    
    def test_get_mechanic_not_found(self):
        """Test retrieving a non-existent mechanic"""
        response = self.client.get(
            '/api/mechanics/999',
            headers=self.auth_header
        )
        
        self.assertEqual(response.status_code, 404)
        data = json.loads(response.data)
        self.assertEqual(data['message'], 'Mechanic not found')
    
    def test_create_mechanic_missing_name(self):
        """Test creating mechanic without name"""
        response = self.client.post(
            '/api/mechanics',
            data=json.dumps({
                'specialization': 'Electrical Systems',
                'years_experience': 5,
                'hourly_rate': 65.00
            }),
            content_type='application/json',
            headers=self.auth_header
        )
        
        self.assertEqual(response.status_code, 400)
        data = json.loads(response.data)
        self.assertIn('Missing required fields', data['message'])
    
    def test_create_mechanic_missing_specialization(self):
        """Test creating mechanic without specialization"""
        response = self.client.post(
            '/api/mechanics',
            data=json.dumps({
                'name': 'Bob Johnson',
                'years_experience': 5,
                'hourly_rate': 65.00
            }),
            content_type='application/json',
            headers=self.auth_header
        )
        
        self.assertEqual(response.status_code, 400)
        data = json.loads(response.data)
        self.assertIn('Missing required fields', data['message'])
    
    def test_create_mechanic_missing_experience(self):
        """Test creating mechanic without years of experience"""
        response = self.client.post(
            '/api/mechanics',
            data=json.dumps({
                'name': 'Bob Johnson',
                'specialization': 'Electrical Systems',
                'hourly_rate': 65.00
            }),
            content_type='application/json',
            headers=self.auth_header
        )
        
        self.assertEqual(response.status_code, 400)
        data = json.loads(response.data)
        self.assertIn('Missing required fields', data['message'])
    
    def test_create_mechanic_missing_rate(self):
        """Test creating mechanic without hourly rate"""
        response = self.client.post(
            '/api/mechanics',
            data=json.dumps({
                'name': 'Bob Johnson',
                'specialization': 'Electrical Systems',
                'years_experience': 5
            }),
            content_type='application/json',
            headers=self.auth_header
        )
        
        self.assertEqual(response.status_code, 400)
        data = json.loads(response.data)
        self.assertIn('Missing required fields', data['message'])
    
    def test_update_mechanic_not_found(self):
        """Test updating a non-existent mechanic"""
        response = self.client.put(
            '/api/mechanics/999',
            data=json.dumps({
                'name': 'Updated Name'
            }),
            content_type='application/json',
            headers=self.auth_header
        )
        
        self.assertEqual(response.status_code, 404)
        data = json.loads(response.data)
        self.assertEqual(data['message'], 'Mechanic not found')
    
    def test_update_mechanic_no_data(self):
        """Test updating mechanic with no data"""
        response = self.client.put(
            '/api/mechanics/1',
            data=json.dumps({}),
            content_type='application/json',
            headers=self.auth_header
        )
        
        self.assertEqual(response.status_code, 400)
        data = json.loads(response.data)
        self.assertEqual(data['message'], 'No data provided')
    
    def test_delete_mechanic_not_found(self):
        """Test deleting a non-existent mechanic"""
        response = self.client.delete(
            '/api/mechanics/999',
            headers=self.auth_header
        )
        
        self.assertEqual(response.status_code, 404)
        data = json.loads(response.data)
        self.assertEqual(data['message'], 'Mechanic not found')
    
    def test_create_mechanic_no_token(self):
        """Test creating mechanic without authentication"""
        response = self.client.post(
            '/api/mechanics',
            data=json.dumps({
                'name': 'Bob Johnson',
                'specialization': 'Electrical Systems',
                'years_experience': 5,
                'hourly_rate': 65.00
            }),
            content_type='application/json'
        )
        
        self.assertEqual(response.status_code, 401)
        data = json.loads(response.data)
        self.assertEqual(data['message'], 'Token is missing')


if __name__ == '__main__':
    unittest.main()
