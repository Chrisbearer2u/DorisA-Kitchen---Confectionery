import os
import tempfile
import unittest

import app as application


class BackendTests(unittest.TestCase):
    def setUp(self):
        handle, path = tempfile.mkstemp(suffix=".db")
        os.close(handle)
        os.unlink(path)
        application.DATABASE_PATH = path
        application.initialize_database()
        self.client = application.app.test_client()

    def tearDown(self):
        if os.path.exists(application.DATABASE_PATH):
            os.unlink(application.DATABASE_PATH)

    def test_health(self):
        response = self.client.get("/api/health")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.get_json(), {"status": "ok"})

    def test_services(self):
        response = self.client.get("/api/services")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.get_json()["services"]), 6)

    def test_contact_submission(self):
        response = self.client.post("/api/contact", json={
            "name": "Ada",
            "email": "ada@example.com",
            "phone": "+234",
            "message": "Please provide a quote.",
        })
        self.assertEqual(response.status_code, 201)
        self.assertIn("id", response.get_json())

    def test_contact_validation(self):
        response = self.client.post("/api/contact", json={"name": "Ada"})
        self.assertEqual(response.status_code, 400)


if __name__ == "__main__":
    unittest.main()
