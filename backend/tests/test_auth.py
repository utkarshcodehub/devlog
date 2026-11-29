import os
import sys
import unittest
from types import SimpleNamespace
from unittest.mock import patch

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

os.environ.setdefault("GROQ_API_KEY", "gsk_test_placeholder")
os.environ.setdefault("SUPABASE_URL", "https://example.supabase.co")
os.environ.setdefault("SUPABASE_KEY", "test-anon-key")

from fastapi import HTTPException

import main


class AuthTests(unittest.TestCase):
    def test_user_id_comes_from_supabase_verified_user(self):
        response = SimpleNamespace(user=SimpleNamespace(id="verified-user"))
        with patch.object(main.supabase.auth, "get_user", return_value=response) as get_user:
            self.assertEqual(main.get_user_id("Bearer valid-token"), "verified-user")
        get_user.assert_called_once_with("valid-token")

    def test_invalid_token_is_rejected(self):
        with patch.object(main.supabase.auth, "get_user", side_effect=ValueError):
            with self.assertRaises(HTTPException) as error:
                main.get_user_id("Bearer forged-token")
        self.assertEqual(error.exception.status_code, 401)

    def test_non_bearer_authorization_is_rejected(self):
        with self.assertRaises(HTTPException) as error:
            main.get_user_id("Basic credentials")
        self.assertEqual(error.exception.status_code, 401)


if __name__ == "__main__":
    unittest.main()
