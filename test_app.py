import unittest

from app import app


class AppTest(unittest.TestCase):
    def setUp(self):
        self.client = app.test_client()

    def test_index(self):
        self.assertEqual(self.client.get("/").status_code, 200)

    def test_hello(self):
        resp = self.client.get("/hello?name=TEST")
        self.assertEqual(resp.status_code, 200)
        self.assertIn(b"Hola TEST", resp.data)


if __name__ == "__main__":
    unittest.main()
