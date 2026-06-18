from app.core.constants import ROLE_ADMIN, ROLE_STAFF
from app.models.user import User
from app.repositories.user_repository import UserRepository
from app.services.exceptions import ValidationError
from app.services.helpers import require_found
from app.utils.password_hasher import hash_password


VALID_ROLES = {ROLE_ADMIN, ROLE_STAFF}


def _validate_email(email: str) -> None:
    if email and ("@" not in email or "." not in email.rsplit("@", 1)[-1]):
        raise ValidationError("Email không hợp lệ")


class EmployeeService:
    def __init__(self, user_repository: UserRepository | None = None):
        self.user_repository = user_repository or UserRepository()

    def get_all_users(self) -> list[User]:
        return self.user_repository.get_all_users()

    def create_user(self, username: str, password: str, full_name: str, role: str, email: str = "") -> int:
        username = (username or "").strip()
        password = password or ""
        full_name = (full_name or "").strip()
        email = (email or "").strip()
        role = role or ROLE_STAFF

        self._validate_required(username, full_name, role)
        _validate_email(email)
        if not password:
            raise ValidationError("Mật khẩu là bắt buộc")
        if self.user_repository.find_by_username(username):
            raise ValidationError("Tên đăng nhập đã tồn tại")

        if email and self.user_repository.find_by_email(email):
            raise ValidationError("Email đã được sử dụng cho tài khoản khác")

        return self.user_repository.create_user(username, hash_password(password), full_name, role, email)

    def update_user(
        self,
        user_id: int,
        full_name: str,
        role: str,
        password: str = "",
        email: str = "",
    ) -> bool:
        user = self._require_user(user_id)
        full_name = (full_name or "").strip()
        role = role or ROLE_STAFF
        password = password or ""
        email = (email or "").strip()

        self._validate_required(user.username, full_name, role)
        _validate_email(email)
        existing_email_user = self.user_repository.find_by_email(email) if email else None
        if existing_email_user and int(existing_email_user.id or 0) != int(user_id):
            raise ValidationError("Email đã được sử dụng cho tài khoản khác")
        if user.role == ROLE_ADMIN and role != ROLE_ADMIN and self.user_repository.count_by_role(ROLE_ADMIN) <= 1:
            raise ValidationError("Không thể hạ quyền admin cuối cùng")

        updated = self.user_repository.update_user(user_id, full_name, role, email)
        if password:
            self.user_repository.update_password(user_id, hash_password(password))
        return updated

    def delete_user(self, user_id: int, current_user_id: int | None = None) -> bool:
        user = self._require_user(user_id)
        if current_user_id is not None and int(user_id) == int(current_user_id):
            raise ValidationError("Không thể xóa tài khoản đang đăng nhập")
        if user.role == ROLE_ADMIN and self.user_repository.count_by_role(ROLE_ADMIN) <= 1:
            raise ValidationError("Không thể xóa admin cuối cùng")
        return self.user_repository.delete_user(user_id)

    def _require_user(self, user_id: int) -> User:
        return require_found(
            self.user_repository.get_user_by_id(user_id),
            "Không tìm thấy tài khoản",
        )

    def _validate_required(self, username: str, full_name: str, role: str) -> None:
        if not username:
            raise ValidationError("Tên đăng nhập là bắt buộc")
        if not full_name:
            raise ValidationError("Họ tên là bắt buộc")
        if role not in VALID_ROLES:
            raise ValidationError("Vai trò không hợp lệ")
