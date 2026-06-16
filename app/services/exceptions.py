class ServiceError(RuntimeError):
    """Base exception for business-layer failures."""


class ValidationError(ServiceError):
    """Raised when user input or business data is invalid."""


class AuthError(ServiceError):
    """Raised when login credentials are invalid."""


class NotFoundError(ServiceError):
    """Raised when a requested domain object cannot be found."""


class StockError(ServiceError):
    """Raised when a stock operation would create invalid inventory."""
