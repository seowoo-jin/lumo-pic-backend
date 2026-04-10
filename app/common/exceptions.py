class AppException(Exception):
    def __init__(self, message, status_code=400):
        super().__init__(message)
        self.message = message
        self.status_code = status_code


class UnauthorizedException(AppException):
    def __init__(self, message='Unauthorized'):
        super().__init__(message, 401)


class ForbiddenException(AppException):
    def __init__(self, message='Forbidden'):
        super().__init__(message, 403)


class NotFoundException(AppException):
    def __init__(self, message='Not found'):
        super().__init__(message, 404)


class ConflictException(AppException):
    def __init__(self, message='Conflict'):
        super().__init__(message, 409)


class ValidationException(AppException):
    def __init__(self, message='Validation error'):
        super().__init__(message, 422)


class BadRequestException(AppException):
    def __init__(self, message='Bad request'):
        super().__init__(message, 400)
