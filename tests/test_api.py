import unittest
from fastapi.testclient import TestClient
from app.__init__ import app
from app.database import Base, engine

class TestAPI(unittest.TestCase):

    def setUp(self):
        self.client = TestClient(app)
        # Reset the database
        Base.metadata.drop_all(bind=engine)
        Base.metadata.create_all(bind=engine)

    def test_register_user(self):
        response = self.client.post("/register", json={
            "username": "testuser",
            "email": "testuser@example.com",
            "password": "password123"
        })
        self.assertEqual(response.status_code, 200)
        self.assertIn("message", response.json())

    def test_login_user(self):
        # First, register the user
        self.client.post("/register", json={
            "username": "testuser",
            "email": "testuser@example.com",
            "password": "password123"
        })
        # Then, test login
        response = self.client.post("/login", json={
            "username": "testuser",
            "password": "password123"
        })
        self.assertEqual(response.status_code, 200)
        self.assertIn("access_token", response.json())

    def test_create_post(self):
        # First, register and login the user
        self.client.post("/register", json={
            "username": "testuser",
            "email": "testuser@example.com",
            "password": "password123"
        })
        login_response = self.client.post("/login", json={
            "username": "testuser",
            "password": "password123"
        })
        token = login_response.json()["access_token"]

        # Test creating a post
        response = self.client.post("/posts", json={"content": "This is a test post.", "user_id": 1},
                                    headers={"Authorization": f"Bearer {token}"})
        self.assertEqual(response.status_code, 200)
        self.assertIn("message", response.json())

    def test_get_posts(self):
        response = self.client.get("/posts")
        self.assertEqual(response.status_code, 200)
        self.assertIsInstance(response.json(), list)

if __name__ == "__main__":
    unittest.main()