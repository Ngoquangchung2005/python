import unittest

from tests.test_bootstrap import configure_test_environment

configure_test_environment()

from app.models.user import User
from app.services.auth_service import AuthService
from app.services.exceptions import AuthError
from app.utils.password_hasher import hash_password, is_password_hash, verify_password


class FakeUserRepository:
    def __init__(self, user=None):
        self.user = user
        self.updated_password = None

    def find_by_username(self, username):
        if self.user and (self.user.username == username or self.user.email == username):
            return self.user
        return None

    def find_by_email(self, email):
        if self.user and self.user.email == email:
            return self.user
        return None

    def get_user_by_id(self, user_id):
        if self.user and self.user.id == user_id:
            return self.user
        return None

    def update_password(self, user_id, password):
        self.updated_password = (user_id, password)
        if self.user:
            self.user.password = password
        return True


class FakeMailService:
    def __init__(self):
        self.sent = None

    def send_password_reset_email(self, to_email, full_name, username, temporary_password):
        self.sent = {
            "to_email": to_email,
            "full_name": full_name,
            "username": username,
            "temporary_password": temporary_password,
        }


class AuthServiceTest(unittest.TestCase):
    def test_login_accepts_hashed_password(self):
        user = User(1, "admin", hash_password("admin123"), "Admin User", "admin")
        repo = FakeUserRepository(user)
        service = AuthService(repo)

        logged_in_user = service.login("admin", "admin123")

        self.assertEqual(logged_in_user.username, "admin")
        self.assertIsNone(repo.updated_password)

    def test_login_rehashes_legacy_plain_text_password(self):
        user = User(1, "staff", "staff123", "Staff User", "staff")
        repo = FakeUserRepository(user)
        service = AuthService(repo)

        service.login("staff", "staff123")

        self.assertIsNotNone(repo.updated_password)
        self.assertEqual(repo.updated_password[0], 1)
        self.assertTrue(is_password_hash(repo.updated_password[1]))
        self.assertTrue(verify_password("staff123", repo.updated_password[1]))

    def test_login_rejects_wrong_password(self):
        user = User(1, "admin", hash_password("admin123"), "Admin User", "admin")
        service = AuthService(FakeUserRepository(user))

        with self.assertRaises(AuthError):
            service.login("admin", "wrong")

    def test_login_accepts_email(self):
        user = User(1, "admin", hash_password("admin123"), "Admin User", "admin", email="admin@example.com")
        service = AuthService(FakeUserRepository(user))

        logged_in_user = service.login("admin@example.com", "admin123")

        self.assertEqual(logged_in_user.username, "admin")

    def test_change_password_hashes_new_password(self):
        user = User(1, "admin", hash_password("admin123"), "Admin User", "admin")
        repo = FakeUserRepository(user)
        service = AuthService(repo)

        changed = service.change_password(1, "admin123", "newpass123", "newpass123")

        self.assertTrue(changed)
        self.assertEqual(repo.updated_password[0], 1)
        self.assertTrue(is_password_hash(repo.updated_password[1]))
        self.assertTrue(verify_password("newpass123", repo.updated_password[1]))
        self.assertFalse(verify_password("admin123", repo.updated_password[1]))

    def test_change_password_rejects_wrong_current_password(self):
        user = User(1, "admin", hash_password("admin123"), "Admin User", "admin")
        service = AuthService(FakeUserRepository(user))

        with self.assertRaises(AuthError):
            service.change_password(1, "wrong", "newpass123", "newpass123")

    def test_request_password_reset_sends_temporary_password_and_hashes_it(self):
        user = User(1, "staff", hash_password("oldpass123"), "Staff User", "staff", email="staff@example.com")
        repo = FakeUserRepository(user)
        mailer = FakeMailService()
        service = AuthService(repo, mailer)

        sent = service.request_password_reset("staff@example.com")

        self.assertTrue(sent)
        self.assertEqual(mailer.sent["to_email"], "staff@example.com")
        self.assertEqual(mailer.sent["username"], "staff")
        self.assertNotEqual(mailer.sent["temporary_password"], "oldpass123")
        self.assertTrue(verify_password(mailer.sent["temporary_password"], repo.updated_password[1]))


if __name__ == "__main__":
    unittest.main()
