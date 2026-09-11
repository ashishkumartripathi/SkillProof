from fastapi import FastAPI, HTTPException, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware

from backend.app.api.routes_evidence import router as evidence_router
from backend.app.api.routes_projects import router as projects_router
from backend.app.api.routes_users import router as users_router
from backend.app.api.routes_opportunities import (
    router as opportunities_router,
)
from backend.app.api.routes_claims import router as claims_router
from backend.app.api.routes_verification import router as verification_router
from backend.app.api.routes_matches import router as matches_router


app = FastAPI(
    title="SkillProof API",
    description="Backend API for the SkillProof platform",
    version="0.1.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.exception_handler(RequestValidationError)
async def validation_exception_handler(
    request: Request,
    exc: RequestValidationError,
):
    first_error = exc.errors()[0]

    return JSONResponse(
        status_code=422,
        content={
            "error": {
                "code": "VALIDATION_ERROR",
                "message": first_error["msg"],
                "details": {
                    "field": ".".join(
                        str(item) for item in first_error["loc"][1:]
                    )
                },
            }
        },
    )


@app.exception_handler(HTTPException)
async def http_exception_handler(request: Request, exc: HTTPException):
    if isinstance(exc.detail, dict):
        return JSONResponse(
            status_code=exc.status_code,
            content={
                "error": exc.detail
            },
        )

    return JSONResponse(
        status_code=exc.status_code,
        content={
            "error": {
                "code": "HTTP_ERROR",
                "message": str(exc.detail),
                "details": None,
            }
        },
    )


@app.exception_handler(Exception)
async def generic_exception_handler(request: Request, exc: Exception):
    return JSONResponse(
        status_code=500,
        content={
            "error": {
                "code": "INTERNAL_SERVER_ERROR",
                "message": "An unexpected error occurred",
                "details": None,
            }
        },
    )


app.include_router(users_router)
app.include_router(projects_router)
app.include_router(opportunities_router)
app.include_router(evidence_router)
app.include_router(claims_router)
app.include_router(verification_router)
app.include_router(matches_router)


@app.get("/api/health")
def health_check():
    return {
        "status": "ok",
        "service": "SkillProof API",
    }
