import os
import tempfile
import unittest

from app import app, init_db


class ShortenerTests(unittest.TestCase):
    def setUp(self):
        # Each test gets its own temporary database.
        self.folder = tempfile.TemporaryDirectory()
        app.config["DATABASE"] = os.path.join(self.folder.name, "test.db")
        init_db()
        self.client = app.test_client()

    def tearDown(self):
        self.folder.cleanup()

    def shorten(self, url):
        return self.client.post("/api/shorten", json={"url": url})

    def test_shorten_duplicate_and_redirect(self):
        first = self.shorten("https://example.com/page")
        second = self.shorten("https://example.com/page")
        self.assertEqual((first.status_code, second.status_code), (201, 200))
        code = first.get_json()["short_code"]
        self.assertEqual(code, second.get_json()["short_code"])
        response = self.client.get(f"/{code}")
        self.assertEqual(response.status_code, 302)
        self.assertEqual(response.location, "https://example.com/page")

    def test_bad_input(self):
        for url in ["", "hello", "javascript:alert(1)", "http://bad domain.com"]:
            self.assertEqual(self.shorten(url).status_code, 400, url)

    def test_unknown_code(self):
        self.assertEqual(self.client.get("/nope99").status_code, 404)


if __name__ == "__main__":
    unittest.main()
