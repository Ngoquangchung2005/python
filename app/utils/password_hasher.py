import base64
import hashlib
import hmac
import secrets


ALGORITHM = "pbkdf2_sha256"
DEFAULT_ITERATIONS = 260_000
SALT_BYTES = 16


def hash_password(password: str, *, iterations: int = DEFAULT_ITERATIONS, salt: bytes | None = None) -> str:
    password = password or ""
    salt = salt or secrets.token_bytes(SALT_BYTES)
    digest = _derive_password(password, salt, iterations)
    return f"{ALGORITHM}${iterations}${_encode(salt)}${_encode(digest)}"


def verify_password(password: str, stored_password: str) -> bool:
    password = password or ""
    stored_password = stored_password or ""

    if not is_password_hash(stored_password):
        return hmac.compare_digest(
            password.encode("utf-8"),
            stored_password.encode("utf-8"),
        )

    try:
        algorithm, iterations, salt, digest = stored_password.split("$", 3)
        if algorithm != ALGORITHM:
            return False
        expected_digest = _derive_password(password, _decode(salt), int(iterations))
        return hmac.compare_digest(expected_digest, _decode(digest))
    except (TypeError, ValueError, OverflowError):
        return False


def needs_rehash(stored_password: str) -> bool:
    if not is_password_hash(stored_password):
        return True

    try:
        _algorithm, iterations, _salt, _digest = stored_password.split("$", 3)
        return int(iterations) < DEFAULT_ITERATIONS
    except (TypeError, ValueError, OverflowError):
        return True


def is_password_hash(stored_password: str) -> bool:
    return (stored_password or "").startswith(f"{ALGORITHM}$")


def _derive_password(password: str, salt: bytes, iterations: int) -> bytes:
    return hashlib.pbkdf2_hmac(
        "sha256",
        password.encode("utf-8"),
        salt,
        iterations,
    )


def _encode(value: bytes) -> str:
    return base64.urlsafe_b64encode(value).decode("ascii").rstrip("=")


def _decode(value: str) -> bytes:
    padding = "=" * (-len(value) % 4)
    return base64.urlsafe_b64decode(value + padding)
