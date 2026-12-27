import typing

from .api_error import ApiError
from .unchecked_base_model import construct_type


def error_for_status(status_code: int, headers: typing.Dict[str, str], body: typing.Any) -> ApiError:
    """Pick the error class by the HTTP status, whichever statuses the method declares."""
    from .. import errors
    from ..types.error_response import ErrorResponse

    untyped_body: typing.Dict[int, typing.Callable[..., ApiError]] = {
        400: errors.BadRequestError,
        401: errors.UnauthorizedError,
        403: errors.ForbiddenError,
        404: errors.NotFoundError,
        413: errors.ContentTooLargeError,
        429: errors.TooManyRequestsError,
        502: errors.BadGatewayError,
        503: errors.ServiceUnavailableError,
    }
    typed_body: typing.Dict[int, typing.Callable[..., ApiError]] = {
        402: errors.PaymentRequiredError,
        408: errors.RequestTimeoutError,
        409: errors.ConflictError,
        416: errors.RangeNotSatisfiableError,
        500: errors.InternalServerError,
    }
    if status_code in untyped_body:
        return untyped_body[status_code](headers=headers, body=body)
    if status_code in typed_body and isinstance(body, dict):
        return typed_body[status_code](headers=headers, body=construct_type(type_=ErrorResponse, object_=body))
    return ApiError(status_code=status_code, headers=headers, body=body)
