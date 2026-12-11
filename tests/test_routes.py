import unittest
from main import app
from endpoints.dashboard import SECTIONS

class RoutesTest(unittest.TestCase):
    def setUp(self):
        self.client = app.test_client()

    def test_login(self):
        self.assertEqual(self.client.get("/").status_code, 200)
        self.assertEqual(self.client.get("/login").status_code, 200)

    def test_preview_sections(self):
        for section in SECTIONS:
            with self.subTest(section=section):
                self.assertEqual(self.client.get("/preview/" + section).status_code, 200)

    def test_unknown_section(self):
        self.assertEqual(self.client.get("/preview/unknown").status_code, 404)

    def test_health(self):
        self.assertEqual(self.client.get("/api/health").get_json(), {"status": "ok"})

    def test_no_fake_login(self):
        self.assertEqual(self.client.post("/login").status_code, 405)

if __name__ == "__main__":
    unittest.main()
