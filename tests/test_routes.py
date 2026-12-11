import unittest
from main import create_app
from endpoints.dashboard import SECTIONS

class RoutesTest(unittest.TestCase):
    def setUp(self):
        self.client = create_app({"TESTING": True, "SECRET_KEY": "test-key", "SQLALCHEMY_DATABASE_URI": "sqlite:///:memory:", "ACCOUNT_ENABLED": False}).test_client()

    def test_login(self):
        self.assertEqual(self.client.get("/").status_code, 200)
        self.assertEqual(self.client.get("/login").status_code, 200)

    def test_preview_sections(self):
        for section in SECTIONS:
            with self.subTest(section=section):
                self.assertEqual(self.client.get("/preview/" + section).status_code, 200)

    def test_workspace_shell(self):
        page = self.client.get("/preview").get_data(as_text=True)
        for marker in ("workspace-v2", "command-dialog", "sidebar-toggle", "idea-form"):
            self.assertIn(marker, page)
        self.assertNotIn('name="csrf_token"', page)

    def test_studio_shell(self):
        page = self.client.get("/preview/studio").get_data(as_text=True)
        for marker in ("studio-prompt", "studio-format", "inspector", "Результаты"):
            self.assertIn(marker, page)

    def test_settings_modal(self):
        page = self.client.get("/preview/settings?tab=integrations").get_data(as_text=True)
        self.assertIn('id="settings-dialog"', page)
        self.assertIn('data-initial="true"', page)
        self.assertIn('id="provider-dialog"', page)
        self.assertIn("Свой API", page)
        self.assertIn('value="managed"', page)
        self.assertIn('value="custom"', page)
        self.assertIn("Что создадим сегодня?", page)
        home = self.client.get("/preview").get_data(as_text=True)
        self.assertIn('data-initial="false"', home)
        self.assertNotIn('name="api_key"', home)

    def test_unknown_section(self):
        self.assertEqual(self.client.get("/preview/unknown").status_code, 404)

    def test_health(self):
        self.assertEqual(self.client.get("/api/health").get_json(), {"status": "ok"})

    def test_login_requires_csrf(self):
        self.assertEqual(self.client.post("/login").status_code, 400)

if __name__ == "__main__":
    unittest.main()
