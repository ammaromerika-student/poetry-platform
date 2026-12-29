from fastapi import FastAPI, Request
from fastapi.encoders import jsonable_encoder
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.config import settings
from app.routers import ask, auth, collections, feed, health, poems, users

app = FastAPI(title="Poetry Platform API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origin_list,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(health.router, prefix="/api")
app.include_router(auth.router, prefix="/api")
app.include_router(poems.router, prefix="/api")
app.include_router(collections.router, prefix="/api")
app.include_router(users.router, prefix="/api")
app.include_router(feed.router, prefix="/api")
app.include_router(ask.router, prefix="/api")


@app.exception_handler(RequestValidationError)
def validation_error(request: Request, error: RequestValidationError) -> JSONResponse:
    # FastAPI's usual response, without "input", which would echo passwords back.
    detail = [{k: v for k, v in item.items() if k != "input"} for item in error.errors()]
    return JSONResponse(status_code=422, content={"detail": jsonable_encoder(detail)})
