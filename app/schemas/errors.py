from pydantic import BaseModel


class ErrorResponse(BaseModel):
    """Standard error response returned by explicit API exceptions."""

    detail: str

