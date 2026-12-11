"""Khởi tạo FastAPI; các endpoint được chia theo module nghiệp vụ."""

import os
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError
from sqlalchemy import select
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError, OperationalError
from app.domain.models import MutationLock
from app.infrastructure import db as db_config
from app.presentation.api.v1.endpoints import (
    auth,
    tables,
    orders,
    serving,
    payments,
    handovers,
    workspace,
    reports,
    management,
)

app = FastAPI(title="Nhậu Tự Do · Quản lý nhà hàng", version="1.2.0")
app.add_middleware(
    CORSMiddleware,
    allow_origins=os.getenv(
        "CORS_ORIGINS", "http://127.0.0.1:5173,http://localhost:5173"
    ).split(","),
    allow_methods=["GET", "POST", "PATCH"],
    allow_headers=["Authorization", "Content-Type", "Idempotency-Key"],
)


@app.exception_handler(RequestValidationError)
async def validation(req, exc):
    return JSONResponse(
        status_code=422,
        content={
            "detail": "Kiểm tra lại các trường nhập. Số lượng, mã đối tượng hoặc nội dung chưa hợp lệ.",
            "fields": [
                {"field": ".".join(map(str, e["loc"][1:])), "message": e["msg"]}
                for e in exc.errors()
            ],
        },
    )


@app.exception_handler(IntegrityError)
async def integrity(req, exc):
    return JSONResponse(
        status_code=409,
        content={"detail": "Dữ liệu vừa thay đổi hoặc trùng lặp. Tải lại để kiểm tra."},
    )


@app.exception_handler(OperationalError)
async def database(req, exc):
    return JSONResponse(
        status_code=503,
        content={
            "detail": "Cơ sở dữ liệu đang bận hoặc chưa sẵn sàng. Thử tải lại sau."
        },
    )


@app.get("/health", tags=["Hệ thống"])
def health():
    with Session(db_config.engine) as db:
        db.execute(select(MutationLock.id).limit(1))
    return {
        "status": "ok",
        "database": db_config.engine.dialect.name,
        "mode": "FULL_PRODUCT",
    }


for router in (
    auth.router,
    tables.router,
    orders.router,
    serving.router,
    payments.router,
    handovers.router,
    workspace.router,
    reports.router,
    management.router,
):
    app.include_router(router)
