import unittest
from fastapi.testclient import TestClient
from app import create_app
from app.models import User, Post, Base
from app.database import engine, SessionLocal

class TestPostCreation(unittest.TestCase):

    def setUp(self):
        self.app = create_app()
        self.client = TestClient(self.app)

        # Drop and recreate the database to ensure a clean state
        Base.metadata.drop_all(bind=engine)
        Base.metadata.create_all(bind=engine)

        with SessionLocal() as session:
            user = User(username='testuser', email='test@example.com', password_hash='hashedpassword')
            session.add(user)
            session.commit()

    def tearDown(self):
        # Drop test database
        Base.metadata.drop_all(bind=engine)

    def test_create_post(self):
        # Ensure a clean database state before the test
        Base.metadata.drop_all(bind=engine)
        Base.metadata.create_all(bind=engine)

        # Simulate user login by directly setting up the database
        with SessionLocal() as session:
            # Ensure the user exists in the database
            session.add(User(username='testuser', email='test@example.com', password_hash='hashedpassword'))
            session.commit()

        # Send a POST request to create a post
        response = self.client.post('/create_post', params={
            'content': 'This is a test post.',
            'user_id': 1
        })

        print("Response JSON:", response.json())  # Log the response JSON for debugging

        self.assertEqual(response.status_code, 200)
        self.assertIn('Post created successfully!', response.json()['message'])

class TestPostLiking(unittest.TestCase):

    def setUp(self):
        self.app = create_app()
        self.client = TestClient(self.app)

        # Create test database
        Base.metadata.drop_all(bind=engine)
        Base.metadata.create_all(bind=engine)
        with SessionLocal() as session:
            user = User(username='testuser', email='test@example.com', password_hash='hashedpassword')
            session.add(user)
            post = Post(content='Test post', user_id=1)
            session.add(post)
            session.commit()

    def tearDown(self):
        # Drop test database
        Base.metadata.drop_all(bind=engine)

    def test_like_post(self):
        response = self.client.post('/like_post', params={'post_id': 1})
        self.assertEqual(response.status_code, 200)
        self.assertIn('Post liked successfully!', response.json()['message'])
        self.assertEqual(response.json()['likes'], 1)

class TestPostReplying(unittest.TestCase):

    def setUp(self):
        self.app = create_app()
        self.client = TestClient(self.app)

        # Create test database
        Base.metadata.drop_all(bind=engine)
        Base.metadata.create_all(bind=engine)
        with SessionLocal() as session:
            user = User(username='testuser', email='test@example.com', password_hash='hashedpassword')
            session.add(user)
            post = Post(content='Test post', user_id=1)
            session.add(post)
            session.commit()

    def tearDown(self):
        # Drop test database
        Base.metadata.drop_all(bind=engine)

    def test_reply_to_post(self):
        response = self.client.post('/reply_to_post', params={
            'content': 'This is a reply.',
            'post_id': 1,
            'user_id': 1
        })
        self.assertEqual(response.status_code, 200)
        self.assertIn('Reply added successfully!', response.json()['message'])
        self.assertEqual(response.json()['reply']['content'], 'This is a reply.')

class TestUserProfileViewing(unittest.TestCase):

    def setUp(self):
        self.app = create_app()
        self.client = TestClient(self.app)

        # Create test database
        Base.metadata.drop_all(bind=engine)
        Base.metadata.create_all(bind=engine)
        with SessionLocal() as session:
            user = User(username='testuser', email='test@example.com', password_hash='hashedpassword')
            session.add(user)
            post1 = Post(content='First post', user_id=1)
            post2 = Post(content='Second post', user_id=1)
            session.add_all([post1, post2])
            session.commit()

    def tearDown(self):
        # Drop test database
        Base.metadata.drop_all(bind=engine)

    def test_user_profile(self):
        response = self.client.get('/user_profile/1')
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()['username'], 'testuser')
        self.assertEqual(len(response.json()['posts']), 2)

if __name__ == '__main__':
    unittest.main()