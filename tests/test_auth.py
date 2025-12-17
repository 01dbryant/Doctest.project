import unittest
import json
import sys
import os

# Add parent directory to path to import app modules
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from app import app
from auth_middleware import valid_tokens, generate_token

class TestAuth(unittest.TestCase):
    """Test cases for authentication endpoints"""
    
    def setUp(self):
        """Set up test client and test data"""
        self.app = app
        self.client = self.app.test_client()
        self.app.testing = True
        
        # Clear tokens before each test
        valid_tokens.clear()
        
    def tearDown(self):
        """Clean up after tests"""
        valid_tokens.clear()
    
    # Positive Tests
    
    def test_login_success(self):
        """Test successful login with valid credentials"""
        response = self.client.post(
            '/api/auth/login',
            data=json.dumps({
                'email': 'admin@example.com',
                'password': 'password123'
            }),
            content_type='application/json'
        )
        
        self.assertEqual(response.status_code, 200)
        data = json.loads(response.data)
        self.assertEqual(data['message'], 'Login successful')
        self.assertIn('token', data)
        self.assertIn('user', data)
        self.assertEqual(data['user']['email'], 'admin@example.com')
    
    def test_register_success(self):
        """Test successful user registration"""
        response = self.client.post(
            '/api/auth/register',
            data=json.dumps({
                'email': 'newuser@example.com',
                'password': 'newpassword123',
                'name': 'New User'
            }),
            content_type='application/json'
        )
        
        self.assertEqual(response.status_code, 201)
        data = json.loads(response.data)
        self.assertEqual(data['message'], 'Registration successful')
        self.assertIn('token', data)
        self.assertIn('user', data)
        self.assertEqual(data['user']['name'], 'New User')
        self.assertEqual(data['user']['email'], 'newuser@example.com')
    
    # Negative Tests
    
    def test_login_missing_email(self):
        """Test login fails when email is missing"""
        response = self.client.post(
            '/api/auth/login',
            data=json.dumps({
                'password': 'password123'
            }),
            content_type='application/json'
        )
        
        self.assertEqual(response.status_code, 400)
        data = json.loads(response.data)
        self.assertEqual(data['message'], 'Email and password are required')
    
    def test_login_missing_password(self):
        """Test login fails when password is missing"""
        response = self.client.post(
            '/api/auth/login',
            data=json.dumps({
                'email': 'admin@example.com'
            }),
            content_type='application/json'
        )
        
        self.assertEqual(response.status_code, 400)
        data = json.loads(response.data)
        self.assertEqual(data['message'], 'Email and password are required')
    
    def test_login_invalid_credentials(self):
        """Test login fails with invalid credentials"""
        response = self.client.post(
            '/api/auth/login',
            data=json.dumps({
                'email': 'admin@example.com',
                'password': 'wrongpassword'
            }),
            content_type='application/json'
        )
        
        self.assertEqual(response.status_code, 401)
        data = json.loads(response.data)
        self.assertEqual(data['message'], 'Invalid credentials')
    
    def test_login_nonexistent_user(self):
        """Test login fails for non-existent user"""
        response = self.client.post(
            '/api/auth/login',
            data=json.dumps({
                'email': 'nonexistent@example.com',
                'password': 'password123'
            }),
            content_type='application/json'
        )
        
        self.assertEqual(response.status_code, 401)
        data = json.loads(response.data)
        self.assertEqual(data['message'], 'Invalid credentials')
    
    def test_register_missing_email(self):
        """Test registration fails when email is missing"""
        response = self.client.post(
            '/api/auth/register',
            data=json.dumps({
                'password': 'password123',
                'name': 'Test User'
            }),
            content_type='application/json'
        )
        
        self.assertEqual(response.status_code, 400)
        data = json.loads(response.data)
        self.assertEqual(data['message'], 'Email, password, and name are required')
    
    def test_register_missing_password(self):
        """Test registration fails when password is missing"""
        response = self.client.post(
            '/api/auth/register',
            data=json.dumps({
                'email': 'test@example.com',
                'name': 'Test User'
            }),
            content_type='application/json'
        )
        
        self.assertEqual(response.status_code, 400)
        data = json.loads(response.data)
        self.assertEqual(data['message'], 'Email, password, and name are required')
    
    def test_register_missing_name(self):
        """Test registration fails when name is missing"""
        response = self.client.post(
            '/api/auth/register',
            data=json.dumps({
                'email': 'test@example.com',
                'password': 'password123'
            }),
            content_type='application/json'
        )
        
        self.assertEqual(response.status_code, 400)
        data = json.loads(response.data)
        self.assertEqual(data['message'], 'Email, password, and name are required')
    
    def test_register_duplicate_user(self):
        """Test registration fails for existing user"""
        response = self.client.post(
            '/api/auth/register',
            data=json.dumps({
                'email': 'admin@example.com',
                'password': 'password123',
                'name': 'Admin User'
            }),
            content_type='application/json'
        )
        
        self.assertEqual(response.status_code, 409)
        data = json.loads(response.data)
        self.assertEqual(data['message'], 'User already exists')
    
    def test_login_empty_request_body(self):
        """Test login fails with empty request body"""
        response = self.client.post(
            '/api/auth/login',
            data=json.dumps({}),
            content_type='application/json'
        )
        
        self.assertEqual(response.status_code, 400)
        data = json.loads(response.data)
        self.assertEqual(data['message'], 'Email and password are required')
    
    def test_register_empty_request_body(self):
        """Test registration fails with empty request body"""
        response = self.client.post(
            '/api/auth/register',
            data=json.dumps({}),
            content_type='application/json'
        )
        
        self.assertEqual(response.status_code, 400)
        data = json.loads(response.data)
        self.assertEqual(data['message'], 'Email, password, and name are required')


if __name__ == '__main__':
    unittest.main()
