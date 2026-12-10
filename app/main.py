import os
from contextlib import asynccontextmanager, closing
from pathlib import Path

from fastapi import Depends, FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles
from starlette.concurrency import run_in_threadpool

from app import auth
from app.database.database import conectar, inicializar_banco
from app.routers import (
    abastecimentos,
    administracao,
    custos,
    dashboard,
    diario_bordo,
    inspecoes,
    manutencoes,
    motoristas,
    trocas_oleo,
    veiculos,
)


@asynccontextmanager
async def lifespan(app: FastAPI):
    inicializar_banco()
    auth.init_auth()
    inspecoes.init_inspections()
    yield


app = FastAPI(title="FleetFlow", lifespan=lifespan)
app.add_middleware(
    CORSMiddleware,
    allow_origins=os.getenv("FLEETFLOW_ORIGINS", "http://localhost:5173,http://127.0.0.1:5173").split(","),
    allow_methods=["GET", "POST", "PATCH", "DELETE"],
    allow_headers=["Authorization", "Content-Type"],
)


@app.exception_handler(RequestValidationError)
async def validation_error(request: Request, error: RequestValidationError):
    details = [
        {key: item[key] for key in ("loc", "msg", "type")}
        for item in error.errors()
    ]
    return JSONResponse({"detail": details}, status_code=422)


@app.middleware("http")
async def audit(request: Request, call_next):
    response = await call_next(request)
    response.headers["X-Content-Type-Options"] = "nosniff"
    if request.url.path.startswith(("/auth/", "/administracao/")):
        response.headers["Cache-Control"] = "no-store"
    if getattr(request.state, "user_id", None):
        response.headers["Cache-Control"] = "no-store"
        if request.method in {"POST", "PATCH", "PUT", "DELETE"}:
            await run_in_threadpool(auth.record_audit, request.state.user_id, request.method,
                                    request.scope["route"].path, response.status_code)
    return response


@app.get("/health")
def health():
    with closing(conectar()) as connection:
        connection.execute("SELECT 1").fetchone()
    return {"status": "ok", "demo": os.getenv("FLEETFLOW_DEMO") == "1"}


app.include_router(auth.router)
app.include_router(administracao.router)
for module in (veiculos, motoristas, abastecimentos, diario_bordo, inspecoes, manutencoes, dashboard, trocas_oleo, custos):
    app.include_router(module.router, dependencies=[Depends(auth.authorize)])

dist = Path(__file__).resolve().parents[1] / "frontend" / "dist"
if dist.is_dir():
    app.mount("/", StaticFiles(directory=dist, html=True), name="frontend")
