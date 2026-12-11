import re
import unittest
from main import create_app
from extensions import db
from models import User


class SettingsTest(unittest.TestCase):
    def setUp(self):
        self.app = create_app({"TESTING": True, "SECRET_KEY": "test-key",
                               "SQLALCHEMY_DATABASE_URI": "sqlite:///:memory:",
                               "ACCOUNT_ENABLED": True})
        self.client = self.app.test_client()
        with self.app.app_context():
            db.create_all()
            user = User(email="test@example.com")
            user.set_password("old-test-password")
            db.session.add(user)
            db.session.commit()

    def tearDown(self):
        with self.app.app_context():
            db.session.remove()
            db.drop_all()

    def token(self, path):
        return re.search(r'name="csrf_token" value="([^"]+)"',
                         self.client.get(path).get_data(as_text=True)).group(1)

    def login(self):
        return self.client.post("/login", data={"email": "test@example.com",
            "password": "old-test-password", "csrf_token": self.token("/login")})

    def test_preview_settings(self):
        for tab in ("profile", "preferences", "security", "notifications", "organization", "billing", "integrations", "invalid"):
            response = self.client.get("/preview/settings?tab=" + tab)
            self.assertEqual(response.status_code, 200)
            self.assertNotIn(b"test@example.com", response.data)

    def test_private_settings(self):
        self.assertEqual(self.client.get("/workspace/settings").status_code, 302)
        self.login()
        self.assertIn(b"test@example.com", self.client.get("/workspace/settings").data)

    def test_password_change(self):
        self.login()
        path = "/workspace/settings?tab=security"
        result = self.client.post("/workspace/settings/password", data={
            "current_password": "old-test-password", "new_password": "new-test-password",
            "confirm_password": "new-test-password", "csrf_token": self.token(path)})
        self.assertEqual(result.status_code, 303)
        self.assertEqual(self.client.get("/workspace").status_code, 302)
        with self.app.app_context():
            user = db.session.execute(db.select(User)).scalar_one()
            self.assertTrue(user.check_password("new-test-password"))
            self.assertFalse(user.check_password("old-test-password"))

    def test_password_csrf(self):
        self.login()
        self.assertEqual(self.client.post("/workspace/settings/password").status_code, 400)

    def test_wrong_current_password(self):
        self.login()
        path = "/workspace/settings?tab=security"
        self.client.post("/workspace/settings/password", data={
            "current_password": "wrong", "new_password": "new-test-password",
            "confirm_password": "new-test-password", "csrf_token": self.token(path)})
        with self.app.app_context():
            self.assertTrue(db.session.execute(db.select(User)).scalar_one().check_password("old-test-password"))
