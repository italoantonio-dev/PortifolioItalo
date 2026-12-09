from __future__ import annotations

import hashlib
import hmac
import os
from contextlib import asynccontextmanager
from typing import Literal
from urllib.parse import quote

import asyncpg
from fastapi import FastAPI, HTTPException, Request
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from pydantic import BaseModel, EmailStr, Field, field_validator, model_validator
from redis.asyncio import Redis
from redis.exceptions import RedisError


INTEREST_TYPES = Literal["opportunity", "project", "technical", "other"]
MAX_REQUEST_BYTES = 16_384
RATE_LIMIT_COUNT = 5
RATE_LIMIT_SECONDS = 3_600
RATE_LIMIT_SCRIPT = """
local count = redis.call('INCR', KEYS[1])
if count == 1 then
  redis.call('EXPIRE', KEYS[1], ARGV[1])
end
return count
"""


def configured_origins() -> list[str]:
    raw = os.getenv(
        "CORS_ORIGINS",
        "https://italoantonio-dev.github.io,http://localhost:5500,http://127.0.0.1:5500",
    )
    return [origin.strip() for origin in raw.split(",") if origin.strip()]


def build_database_url() -> str:
    explicit = os.getenv("DATABASE_URL")
    if explicit:
        return explicit
    user = quote(os.environ["APP_DB_USER"], safe="")
    password = quote(os.environ["APP_DB_PASSWORD"], safe="")
    database = quote(os.getenv("POSTGRES_DB", "portfolio"), safe="")
    return f"postgresql://{user}:{password}@postgres:5432/{database}"


def build_redis_url() -> str:
    explicit = os.getenv("REDIS_URL")
    if explicit:
        return explicit
    password = quote(os.environ["REDIS_PASSWORD"], safe="")
    return f"redis://:{password}@redis:6379/0"


class LeadSubmission(BaseModel):
    model_config = {"extra": "forbid"}

    name: str = Field(min_length=2, max_length=80)
    email: EmailStr
    company: str | None = Field(default=None, max_length=120)
    role: str | None = Field(default=None, max_length=80)
    interest: INTEREST_TYPES
    message: str = Field(min_length=10, max_length=2_000)
    privacy_consent: bool
    website: str = Field(default="", max_length=200)

    @field_validator("name", "message", mode="before")
    @classmethod
    def trim_required_text(cls, value: object) -> object:
        return value.strip() if isinstance(value, str) else value

    @field_validator("company", "role", mode="before")
    @classmethod
    def normalize_optional_text(cls, value: object) -> object:
        if value is None:
            return None
        normalized = str(value).strip()
        return normalized or None

    @field_validator("email")
    @classmethod
    def normalize_email(cls, value: EmailStr) -> str:
        return str(value).strip().lower()

    @field_validator("website", mode="before")
    @classmethod
    def normalize_honeypot(cls, value: object) -> str:
        return str(value or "").strip()

    @model_validator(mode="after")
    def require_consent(self) -> "LeadSubmission":
        if not self.privacy_consent:
            raise ValueError("Consentimento obrigatório para enviar o formulário.")
        return self


@asynccontextmanager
async def lifespan(app: FastAPI):
    database_url = build_database_url()
    redis_url = build_redis_url()
    rate_limit_secret = os.environ.get("RATE_LIMIT_SECRET", "")
    if len(rate_limit_secret) < 32:
        raise RuntimeError("RATE_LIMIT_SECRET deve conter pelo menos 32 caracteres.")

    pool = await asyncpg.create_pool(database_url, min_size=1, max_size=5, command_timeout=5)
    redis = Redis.from_url(redis_url, decode_responses=True, socket_connect_timeout=3, socket_timeout=3)
    try:
        await redis.ping()
        app.state.db_pool = pool
        app.state.redis = redis
        app.state.rate_limit_secret = rate_limit_secret.encode("utf-8")
        yield
    finally:
        await redis.aclose()
        await pool.close()


app = FastAPI(
    title="Portfolio Intelligence API",
    version="1.0.0",
    docs_url=None,
    redoc_url=None,
    openapi_url=None,
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=configured_origins(),
    allow_credentials=False,
    allow_methods=["GET", "POST", "OPTIONS"],
    allow_headers=["Content-Type"],
    max_age=600,
)


@app.middleware("http")
async def apply_security_headers(request: Request, call_next):
    content_length = request.headers.get("content-length")
    if content_length:
        try:
            if int(content_length) > MAX_REQUEST_BYTES:
                return JSONResponse(status_code=413, content={"detail": "Requisição muito grande."})
        except ValueError:
            return JSONResponse(status_code=400, content={"detail": "Cabeçalho inválido."})

    response = await call_next(request)
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["Referrer-Policy"] = "no-referrer"
    response.headers["Cache-Control"] = "no-store"
    return response


@app.exception_handler(RequestValidationError)
async def safe_validation_error(_: Request, __: RequestValidationError) -> JSONResponse:
    return JSONResponse(
        status_code=422,
        content={"detail": "Confira os campos obrigatórios, o formato do e-mail e o consentimento."},
    )


async def enforce_rate_limit(request: Request) -> None:
    client_host = request.client.host if request.client else "unknown"
    secret: bytes = request.app.state.rate_limit_secret
    digest = hmac.new(secret, client_host.encode("utf-8"), hashlib.sha256).hexdigest()
    key = "portfolio:lead-rate:" + digest
    try:
        count = await request.app.state.redis.eval(RATE_LIMIT_SCRIPT, 1, key, RATE_LIMIT_SECONDS)
    except RedisError as exc:
        raise HTTPException(status_code=503, detail="Serviço temporariamente indisponível.") from exc

    if int(count) > RATE_LIMIT_COUNT:
        raise HTTPException(status_code=429, detail="Limite temporário de envios atingido. Tente mais tarde.")


@app.get("/healthz")
async def health(request: Request) -> dict[str, str]:
    try:
        await request.app.state.db_pool.fetchval("SELECT 1")
        await request.app.state.redis.ping()
    except (asyncpg.PostgresError, RedisError, AttributeError) as exc:
        raise HTTPException(status_code=503, detail="Dependência indisponível.") from exc
    return {"status": "ok"}


@app.post("/api/v1/leads", status_code=202)
async def create_lead(payload: LeadSubmission, request: Request) -> dict[str, str]:
    await enforce_rate_limit(request)

    # Honeypot: acknowledge generically without storing automated submissions.
    if payload.website:
        return {"status": "accepted", "message": "Recebemos sua mensagem."}

    privacy_version = os.getenv("PRIVACY_NOTICE_VERSION", "2026-12-09-v1")
    try:
        await request.app.state.db_pool.execute(
            """
            INSERT INTO portfolio_leads
                (name, email, company, role, interest, message, privacy_version)
            VALUES ($1, $2, $3, $4, $5, $6, $7)
            """,
            payload.name,
            str(payload.email),
            payload.company,
            payload.role,
            payload.interest,
            payload.message,
            privacy_version,
        )
    except asyncpg.PostgresError as exc:
        raise HTTPException(status_code=503, detail="Não foi possível receber a mensagem agora.") from exc

    return {"status": "accepted", "message": "Mensagem recebida. Obrigado pelo contato!"}
