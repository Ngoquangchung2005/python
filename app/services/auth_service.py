import secrets
import string

from app.models.user import User
from app.repositories.user_repository import UserRepository
from app.services.exceptions import AuthError, NotFoundError, ValidationError
from app.services.mail_service import MailService
from app.utils.password_hasher import hash_password, needs_rehash, verify_password


class AuthService:
    def __init__(
        self,
        user_repository: UserRepository | None = None,
        mail_service: MailService | None = None,
    ):
        self.user_repository = user_repository or UserRepository()
        self.mail_service = mail_service or MailService()

    def login(self, username: str, password: str) -> User:
        username = (username or "").strip()
        password = password or ""

        if not username or not password:
            raise ValidationError("Vui lòng nhập tên đăng nhập và mật khẩu")

        user = self.user_repository.find_by_username(username)
        if user is None or not verify_password(password, user.password):
            raise AuthError("Tên đăng nhập hoặc mật khẩu không đúng")

        if user.id is not None and needs_rehash(user.password):
            self.user_repository.update_password(int(user.id), hash_password(password))

        return user

    def change_password(
        self,
        user_id: int,
        current_password: str,
        new_password: str,
        confirm_password: str,
    ) -> bool:
        current_password = current_password or ""
        new_password = new_password or ""
        confirm_password = confirm_password or ""

        if not user_id:
            raise ValidationError("Tài khoản đăng nhập không hợp lệ")
        if not current_password or not new_password or not confirm_password:
            raise ValidationError("Vui lòng nhập đầy đủ mật khẩu hiện tại, mật khẩu mới và xác nhận")
        if len(new_password) < 6:
            raise ValidationError("Mật khẩu mới phải có ít nhất 6 ký tự")
        if new_password != confirm_password:
            raise ValidationError("Mật khẩu xác nhận chưa trùng khớp")

        user = self.user_repository.get_user_by_id(int(user_id))
        if user is None:
            raise NotFoundError("Không tìm thấy tài khoản đang đăng nhập")
        if not verify_password(current_password, user.password):
            raise AuthError("Mật khẩu hiện tại không đúng")
        if verify_password(new_password, user.password):
            raise ValidationError("Mật khẩu mới phải khác mật khẩu hiện tại")

        return self.user_repository.update_password(int(user_id), hash_password(new_password))

    def request_password_reset(self, email: str) -> bool:
        email = (email or "").strip()
        if not email:
            raise ValidationError("Vui lòng nhập email tài khoản")
        if "@" not in email or "." not in email.rsplit("@", 1)[-1]:
            raise ValidationError("Email không hợp lệ")

        user = self.user_repository.find_by_email(email)
        if user is None or user.id is None:
            raise NotFoundError("Không tìm thấy tài khoản đăng nhập với email này")

        temporary_password = self._generate_temporary_password()
        self.mail_service.send_password_reset_email(
            email,
            user.full_name,
            user.username,
            temporary_password,
        )
        return self.user_repository.update_password(int(user.id), hash_password(temporary_password))

    def _generate_temporary_password(self, length: int = 10) -> str:
        alphabet = string.ascii_letters + string.digits
        return "".join(secrets.choice(alphabet) for _ in range(length))
