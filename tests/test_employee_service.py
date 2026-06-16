import unittest

from tests.test_bootstrap import configure_test_environment

configure_test_environment()

from app.core.constants import ROLE_ADMIN, ROLE_STAFF
from app.models.user import User
from app.services.employee_service import EmployeeService
from app.utils.password_hasher import is_password_hash, verify_password


class FakeUserRepository:
    def __init__(self):
        self.users = {}
        self.created_password = None
        self.updated_password = None

    def get_all_users(self):
        return list(self.users.values())

    def find_by_username(self, username):
        return next((user for user in self.users.values() if user.username == username), None)

    def find_by_email(self, email):
        return next((user for user in self.users.values() if user.email == email), None)

    def create_user(self, username, password, full_name, role, email=""):
        self.created_password = password
        user_id = len(self.users) + 1
        self.users[user_id] = User(user_id, username, password, full_name, role, email=email)
        return user_id

    def get_user_by_id(self, user_id):
        return self.users.get(user_id)

    def update_user(self, user_id, full_name, role, email=""):
        user = self.users[user_id]
        user.full_name = full_name
        user.role = role
        user.email = email
        return True

    def update_password(self, user_id, password):
        self.updated_password = (user_id, password)
        self.users[user_id].password = password
        return True

    def count_by_role(self, role):
        return sum(1 for user in self.users.values() if user.role == role)


class EmployeeServiceTest(unittest.TestCase):
    def test_create_user_hashes_password(self):
        repo = FakeUserRepository()
        service = EmployeeService(repo)

        user_id = service.create_user("staff01", "secret123", "Staff 01", ROLE_STAFF, "staff01@example.com")

        self.assertEqual(user_id, 1)
        self.assertEqual(repo.users[user_id].email, "staff01@example.com")
        self.assertTrue(is_password_hash(repo.created_password))
        self.assertTrue(verify_password("secret123", repo.created_password))

    def test_update_user_hashes_new_password(self):
        repo = FakeUserRepository()
        repo.users[1] = User(1, "admin", "old-password", "Admin User", ROLE_ADMIN)
        repo.users[2] = User(2, "staff", "old-password", "Staff User", ROLE_STAFF)
        service = EmployeeService(repo)

        service.update_user(2, "Staff Updated", ROLE_STAFF, "new-secret")

        self.assertIsNotNone(repo.updated_password)
        self.assertEqual(repo.updated_password[0], 2)
        self.assertTrue(is_password_hash(repo.updated_password[1]))
        self.assertTrue(verify_password("new-secret", repo.updated_password[1]))


if __name__ == "__main__":
    unittest.main()
