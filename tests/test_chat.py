import unittest
from chat import RESPONSES, get_response, normalize_text


class ChatbotTests(unittest.TestCase):
    def test_supported_languages_and_modes(self):
        for language in ("فارسی", "عربی", "ژاپنی", "کره‌ای"):
            for mode in ("دوستانه", "عامیانه", "صمیمی"):
                self.assertIn("default", RESPONSES[language][mode])

    def test_persian_greeting_normalization(self):
        self.assertEqual(normalize_text("درود!"), "سلام")

    def test_response_is_nonempty(self):
        self.assertTrue(get_response("فارسی", "دوستانه", "سلام").strip())


if __name__ == "__main__":
    unittest.main()
