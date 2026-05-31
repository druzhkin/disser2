#!/usr/bin/env python3
"""Основное FastAPI-приложение для API КРТ-планирования."""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from backend.api.routes_core import router as core_router
from backend.api.routes_finance import router as finance_router
from backend.api.routes_optimizer import router as optimizer_router
from backend.api.routes_financial_model import router as fm_router
from backend.api.routes_ontology import router as ontology_router
from backend.api.routes_export import router as export_router
from backend.api.routes_optimization_new import router as optimization_new_router
from backend.core.config import Config

app = FastAPI(title="KRT Planning System", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=Config.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(core_router, prefix="/api")
app.include_router(finance_router, prefix="/api")
app.include_router(optimizer_router, prefix="/api")
app.include_router(fm_router, prefix="/api")
app.include_router(ontology_router, prefix="/api")
app.include_router(export_router, prefix="/api")
app.include_router(optimization_new_router, prefix="/api")


@app.get("/health")
def root_health():
    return {"status": "ok", "service": "krt-planning-system"}


@app.get("/api/health")
def api_health():
    return {"status": "ok", "service": "krt-planning-system"}
