import unittest

from tests.test_bootstrap import configure_test_environment

configure_test_environment()

from app.utils.password_hasher import hash_password, is_password_hash, needs_rehash, verify_password


class PasswordHasherTest(unittest.TestCase):
    def test_hash_password_does_not_store_raw_password(self):
        stored_password = hash_password("secret123", salt=b"fixed-test-salt")

        self.assertTrue(is_password_hash(stored_password))
        self.assertNotIn("secret123", stored_password)
        self.assertTrue(verify_password("secret123", stored_password))
        self.assertFalse(verify_password("wrong", stored_password))

    def test_plain_text_passwords_are_legacy_compatible(self):
        self.assertTrue(verify_password("secret123", "secret123"))
        self.assertFalse(verify_password("wrong", "secret123"))
        self.assertTrue(needs_rehash("secret123"))


if __name__ == "__main__":
    unittest.main()
