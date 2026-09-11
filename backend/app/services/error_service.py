from fastapi import HTTPException


def not_found(message: str) -> HTTPException:
    return HTTPException(
        status_code=404,
        detail={
            "code": "NOT_FOUND",
            "message": message,
            "details": None,
        },
    )


def conflict(message: str) -> HTTPException:
    return HTTPException(
        status_code=409,
        detail={
            "code": "CONFLICT",
            "message": message,
            "details": None,
        },
    )