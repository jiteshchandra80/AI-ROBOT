import os
import unittest
import tempfile
from app import create_app, db
from app.models import User, CodingChallenge

class AIInterviewCoachTestCase(unittest.TestCase):
    def setUp(self):
        # Create a temp DB file path
        self.db_fd, self.db_path = tempfile.mkstemp()
        
        self.app = create_app('config.Config')
        self.app.config['TESTING'] = True
        self.app.config['SQLALCHEMY_DATABASE_URI'] = f'sqlite:///{self.db_path}'
        self.app.config['WTF_CSRF_ENABLED'] = False
        
        self.client = self.app.test_client()
        
        with self.app.app_context():
            db.create_all()
            
    def tearDown(self):
        os.close(self.db_fd)
        os.unlink(self.db_path)
        
    def test_app_instantiation(self):
        """Verify the app initializes and loads without crashing."""
        self.assertIsNotNone(self.app)
        
    def test_auth_routes(self):
        """Verify auth route endpoints load correctly."""
        # Unauthenticated users should be redirected or load login form
        response = self.client.get('/login')
        self.assertEqual(response.status_code, 200)
        self.assertIn(b'AI Interview Coach', response.data)
        
        response = self.client.get('/register')
        self.assertEqual(response.status_code, 200)
        self.assertIn(b'Create Account', response.data)
        
        # Protected pages should redirect to login
        response = self.client.get('/')
        self.assertEqual(response.status_code, 302)
        self.assertTrue(response.location.endswith('/login?next=%2F'))

    def test_user_creation(self):
        """Verify user hashing and SQL commits work."""
        with self.app.app_context():
            user = User(name="Test User", email="test@example.com")
            user.set_password("mypassword")
            db.session.add(user)
            db.session.commit()
            
            # Fetch user
            db_user = User.query.filter_by(email="test@example.com").first()
            self.assertIsNotNone(db_user)
            self.assertTrue(db_user.check_password("mypassword"))
            self.assertFalse(db_user.check_password("wrongpassword"))

    def test_challenges_schema(self):
        """Verify challenge records map database queries."""
        with self.app.app_context():
            c = CodingChallenge(
                title="Reverse a String",
                description="Test reversing string",
                difficulty="Easy",
                category="Strings",
                starter_code="def reverse(s): pass",
                solution="def reverse(s): return s[::-1]",
                test_cases=[{"input": {"s": "abc"}, "expected": "cba"}]
            )
            db.session.add(c)
            db.session.commit()
            
            db_c = CodingChallenge.query.filter_by(title="Reverse a String").first()
            self.assertIsNotNone(db_c)
            self.assertEqual(db_c.test_cases[0]["expected"], "cba")

if __name__ == '__main__':
    unittest.main()
