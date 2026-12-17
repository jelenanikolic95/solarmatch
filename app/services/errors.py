class ServiceError(Exception):
    status_code = 400
    # Extra response headers, e.g. Retry-After
    headers: dict[str, str] | None = None

    def __init__(self, message: str, *, code: str | None = None):
        super().__init__(message)
        self.message = message
        self.code = code


class NotFoundError(ServiceError):
    status_code = 404


class ConflictError(ServiceError):
    status_code = 409
