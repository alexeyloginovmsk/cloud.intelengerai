import re
import unittest
from main import create_app
from extensions import db
from models import User


class AccountTest(unittest.TestCase):
    def setUp(self):
        self.app = create_app({"TESTING": True, "SECRET_KEY": "test-only-secret",
                               "SQLALCHEMY_DATABASE_URI": "sqlite:///:memory:",
                               "ACCOUNT_ENABLED": True})
        self.client = self.app.test_client()
        with self.app.app_context():
            db.create_all()

    def tearDown(self):
        with self.app.app_context():
            db.session.remove()
            db.drop_all()

    def token(self, path):
        response = self.client.get(path)
        return re.search(r'name="csrf_token" value="([^"]+)"', response.get_data(as_text=True)).group(1)

    def register(self, email="Test@example.com", password="long-test-password"):
        return self.client.post("/register", data={"email": email, "password": password,
                                "confirm_password": password, "csrf_token": self.token("/register")})

    def test_workspace_requires_login(self):
        self.assertEqual(self.client.get("/workspace").status_code, 302)
        self.assertEqual(self.client.get("/preview").status_code, 200)

    def test_registration_login_logout(self):
        self.assertEqual(self.register().status_code, 303)
        self.assertIn(b"test@example.com", self.client.get("/workspace").data)
        with self.app.app_context():
            user = db.session.execute(db.select(User)).scalar_one()
            self.assertTrue(user.check_password("long-test-password"))
        self.assertEqual(self.client.post("/logout", data={"csrf_token": self.token("/workspace")}).status_code, 303)
        self.assertEqual(self.client.get("/workspace").status_code, 302)
        self.assertEqual(self.client.post("/login", data={"email": "TEST@example.com",
            "password": "long-test-password", "csrf_token": self.token("/login")}).status_code, 303)

    def test_invalid_password(self):
        self.assertEqual(self.register(password="short").status_code, 400)

    def test_wrong_credentials(self):
        self.assertEqual(self.client.post("/login", data={"email": "none@example.com",
            "password": "wrong", "csrf_token": self.token("/login")}).status_code, 401)

    def test_duplicate_email(self):
        self.assertEqual(self.register().status_code, 303)
        self.client.post("/logout", data={"csrf_token": self.token("/workspace")})
        self.assertEqual(self.register("test@example.com").status_code, 409)

    def test_csrf_required(self):
        self.assertEqual(self.client.post("/register", data={}).status_code, 400)
        self.assertEqual(self.client.post("/login", data={}).status_code, 400)
        self.assertEqual(self.client.get("/logout").status_code, 405)

    def test_logout_csrf(self):
        self.register()
        self.assertEqual(self.client.post("/logout").status_code, 400)
        self.assertEqual(self.client.get("/workspace").status_code, 200)
