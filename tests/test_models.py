import unittest
from flask import Flask
from extensions import db
from models import User
from sqlalchemy.exc import IntegrityError


class UserModelTest(unittest.TestCase):
    def setUp(self):
        app = Flask(__name__)
        app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///:memory:"
        db.init_app(app)
        self.context = app.app_context()
        self.context.push()
        db.create_all()

    def tearDown(self):
        db.session.remove()
        db.drop_all()
        self.context.pop()

    def test_password_hash(self):
        user = User(email="test@example.com")
        user.set_password("example-test-password")
        self.assertNotEqual(user.password_hash, "example-test-password")
        self.assertTrue(user.check_password("example-test-password"))
        self.assertFalse(user.check_password("wrong"))

    def test_persistence(self):
        user = User(email="test@example.com")
        user.set_password("example-test-password")
        db.session.add(user)
        db.session.commit()
        self.assertIsNotNone(user.id)
        self.assertIsNotNone(user.created_at)

    def test_unique_email(self):
        for _ in range(2):
            user = User(email="test@example.com")
            user.set_password("example-test-password")
            db.session.add(user)
        with self.assertRaises(IntegrityError):
            db.session.commit()
        db.session.rollback()
