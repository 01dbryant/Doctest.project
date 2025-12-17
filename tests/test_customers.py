import unittest
import json
import sys
import os

# Add parent directory to path to import app modules
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from app import app
from auth_middleware import valid_tokens, generate_token
from blueprints.customers import customers_db

class TestCustomers(unittest.TestCase):
    """Test cases for customers endpoints"""
    
    def setUp(self):
        """Set up test client and test data"""
        self.app = app
        self.client = self.app.test_client()
        self.app.testing = True
        
        # Clear tokens and reset database
        valid_tokens.clear()
        
        # Reset customers database to initial state
        customers_db.clear()
        customers_db[1] = {'id': 1, 'name': 'Alice Williams', 'email': 'alice@example.com', 'phone': '555-0101', 'vehicle': 'Toyota Camry 2020'}
        customers_db[2] = {'id': 2, 'name': 'Bob Brown', 'email': 'bob@example.com', 'phone': '555-0102', 'vehicle': 'Honda Accord 2019'}
        
        # Generate valid token for authenticated requests
        self.token = generate_token(1)
        self.auth_header = {'Authorization': f'Bearer {self.token}'}
        
    def tearDown(self):
        """Clean up after tests"""
        valid_tokens.clear()
    
    # Positive Tests
    
    def test_get_all_customers_success(self):
        """Test retrieving all customers"""
        response = self.client.get(
            '/api/customers',
            headers=self.auth_header
        )
        
        self.assertEqual(response.status_code, 200)
        data = json.loads(response.data)
        self.assertIn('customers', data)
        self.assertEqual(len(data['customers']), 2)
    
    def test_get_customer_by_id_success(self):
        """Test retrieving a specific customer by ID"""
        response = self.client.get(
            '/api/customers/1',
            headers=self.auth_header
        )
        
        self.assertEqual(response.status_code, 200)
        data = json.loads(response.data)
        self.assertIn('customer', data)
        self.assertEqual(data['customer']['id'], 1)
        self.assertEqual(data['customer']['name'], 'Alice Williams')
        self.assertEqual(data['customer']['email'], 'alice@example.com')
    
    def test_create_customer_success(self):
        """Test creating a new customer"""
        response = self.client.post(
            '/api/customers',
            data=json.dumps({
                'name': 'Carol Davis',
                'email': 'carol@example.com',
                'phone': '555-0103',
                'vehicle': 'Ford F-150 2021'
            }),
            content_type='application/json',
            headers=self.auth_header
        )
        
        self.assertEqual(response.status_code, 201)
        data = json.loads(response.data)
        self.assertEqual(data['message'], 'Customer created successfully')
        self.assertIn('customer', data)
        self.assertEqual(data['customer']['name'], 'Carol Davis')
        self.assertIn('id', data['customer'])
    
    def test_update_customer_success(self):
        """Test updating an existing customer"""
        response = self.client.put(
            '/api/customers/1',
            data=json.dumps({
                'email': 'alice.williams@example.com',
                'phone': '555-9999'
            }),
            content_type='application/json',
            headers=self.auth_header
        )
        
        self.assertEqual(response.status_code, 200)
        data = json.loads(response.data)
        self.assertEqual(data['message'], 'Customer updated successfully')
        self.assertEqual(data['customer']['email'], 'alice.williams@example.com')
        self.assertEqual(data['customer']['phone'], '555-9999')
    
    def test_delete_customer_success(self):
        """Test deleting a customer"""
        response = self.client.delete(
            '/api/customers/2',
            headers=self.auth_header
        )
        
        self.assertEqual(response.status_code, 200)
        data = json.loads(response.data)
        self.assertEqual(data['message'], 'Customer deleted successfully')
        self.assertEqual(data['customer']['id'], 2)
        
        # Verify customer is deleted
        response = self.client.get(
            '/api/customers/2',
            headers=self.auth_header
        )
        self.assertEqual(response.status_code, 404)
    
    # Negative Tests
    
    def test_get_all_customers_no_token(self):
        """Test getting customers without authentication token"""
        response = self.client.get('/api/customers')
        
        self.assertEqual(response.status_code, 401)
        data = json.loads(response.data)
        self.assertEqual(data['message'], 'Token is missing')
    
    def test_get_all_customers_invalid_token(self):
        """Test getting customers with invalid token"""
        response = self.client.get(
            '/api/customers',
            headers={'Authorization': 'Bearer invalidtoken123'}
        )
        
        self.assertEqual(response.status_code, 401)
        data = json.loads(response.data)
        self.assertEqual(data['message'], 'Invalid or expired token')
    
    def test_get_customer_not_found(self):
        """Test retrieving a non-existent customer"""
        response = self.client.get(
            '/api/customers/999',
            headers=self.auth_header
        )
        
        self.assertEqual(response.status_code, 404)
        data = json.loads(response.data)
        self.assertEqual(data['message'], 'Customer not found')
    
    def test_create_customer_missing_name(self):
        """Test creating customer without name"""
        response = self.client.post(
            '/api/customers',
            data=json.dumps({
                'email': 'test@example.com',
                'phone': '555-0103',
                'vehicle': 'Ford F-150 2021'
            }),
            content_type='application/json',
            headers=self.auth_header
        )
        
        self.assertEqual(response.status_code, 400)
        data = json.loads(response.data)
        self.assertIn('Missing required fields', data['message'])
    
    def test_create_customer_missing_email(self):
        """Test creating customer without email"""
        response = self.client.post(
            '/api/customers',
            data=json.dumps({
                'name': 'Carol Davis',
                'phone': '555-0103',
                'vehicle': 'Ford F-150 2021'
            }),
            content_type='application/json',
            headers=self.auth_header
        )
        
        self.assertEqual(response.status_code, 400)
        data = json.loads(response.data)
        self.assertIn('Missing required fields', data['message'])
    
    def test_create_customer_missing_phone(self):
        """Test creating customer without phone"""
        response = self.client.post(
            '/api/customers',
            data=json.dumps({
                'name': 'Carol Davis',
                'email': 'carol@example.com',
                'vehicle': 'Ford F-150 2021'
            }),
            content_type='application/json',
            headers=self.auth_header
        )
        
        self.assertEqual(response.status_code, 400)
        data = json.loads(response.data)
        self.assertIn('Missing required fields', data['message'])
    
    def test_create_customer_missing_vehicle(self):
        """Test creating customer without vehicle"""
        response = self.client.post(
            '/api/customers',
            data=json.dumps({
                'name': 'Carol Davis',
                'email': 'carol@example.com',
                'phone': '555-0103'
            }),
            content_type='application/json',
            headers=self.auth_header
        )
        
        self.assertEqual(response.status_code, 400)
        data = json.loads(response.data)
        self.assertIn('Missing required fields', data['message'])
    
    def test_update_customer_not_found(self):
        """Test updating a non-existent customer"""
        response = self.client.put(
            '/api/customers/999',
            data=json.dumps({
                'name': 'Updated Name'
            }),
            content_type='application/json',
            headers=self.auth_header
        )
        
        self.assertEqual(response.status_code, 404)
        data = json.loads(response.data)
        self.assertEqual(data['message'], 'Customer not found')
    
    def test_update_customer_no_data(self):
        """Test updating customer with no data"""
        response = self.client.put(
            '/api/customers/1',
            data=json.dumps({}),
            content_type='application/json',
            headers=self.auth_header
        )
        
        self.assertEqual(response.status_code, 400)
        data = json.loads(response.data)
        self.assertEqual(data['message'], 'No data provided')
    
    def test_delete_customer_not_found(self):
        """Test deleting a non-existent customer"""
        response = self.client.delete(
            '/api/customers/999',
            headers=self.auth_header
        )
        
        self.assertEqual(response.status_code, 404)
        data = json.loads(response.data)
        self.assertEqual(data['message'], 'Customer not found')
    
    def test_create_customer_no_token(self):
        """Test creating customer without authentication"""
        response = self.client.post(
            '/api/customers',
            data=json.dumps({
                'name': 'Carol Davis',
                'email': 'carol@example.com',
                'phone': '555-0103',
                'vehicle': 'Ford F-150 2021'
            }),
            content_type='application/json'
        )
        
        self.assertEqual(response.status_code, 401)
        data = json.loads(response.data)
        self.assertEqual(data['message'], 'Token is missing')
    
    def test_create_customer_empty_body(self):
        """Test creating customer with empty request body"""
        response = self.client.post(
            '/api/customers',
            data=json.dumps({}),
            content_type='application/json',
            headers=self.auth_header
        )
        
        self.assertEqual(response.status_code, 400)
        data = json.loads(response.data)
        self.assertIn('Missing required fields', data['message'])


if __name__ == '__main__':
    unittest.main()
