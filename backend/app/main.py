#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
ValueGuard Backend - 个人投资管理系统
FastAPI 应用程序入口点
"""

import os
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.core.config import settings
from app.core.db import create_db_and_tables, test_db_connection
from app.core.logger import configure_logging, log_application_event, log_error


@asynccontextmanager
async def lifespan(app: FastAPI):
    """应用生命周期管理"""
    # 配置日志
    configure_logging(debug=settings.debug)

    # 启动时执行
    log_application_event(
        "Application startup started",
        app_name=settings.app_name,
        version=settings.app_version,
        debug_mode=settings.debug
    )

    try:
        # 测试数据库连接
        db_healthy = await test_db_connection()
        if not db_healthy:
            log_application_event(
                "Database connection failed during startup",
                status="critical"
            )

        # 创建数据库表
        await create_db_and_tables()

        log_application_event(
            "Application startup completed",
            app_name=settings.app_name,
            version=settings.app_version,
            database_healthy=db_healthy
        )

    except Exception as e:
        log_error(e, {"phase": "startup"})
        raise

    yield

    # 关闭时执行
    log_application_event("Application shutdown started")


# 创建 FastAPI 应用实例
app = FastAPI(
    title=settings.app_name,
    version=settings.app_version,
    description="基于价值投资理念的个人投资管理系统后端 API",
    lifespan=lifespan,
    docs_url="/docs" if settings.debug else None,
    redoc_url="/redoc" if settings.debug else None,
)

# 添加 CORS 中间件 - 安全配置
if settings.debug:
    # 开发环境允许本地开发服务器
    allowed_origins = ["http://localhost:3000", "http://localhost:5173"]
else:
    # 生产环境需要从环境变量配置
    allowed_origins = os.getenv("ALLOWED_ORIGINS", "").split(",")
    allowed_origins = [origin.strip() for origin in allowed_origins if origin.strip()]

app.add_middleware(
    CORSMiddleware,
    allow_origins=allowed_origins,
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "DELETE", "OPTIONS"],  # 明确指定允许的方法
    allow_headers=["Content-Type", "Authorization", "Accept"],  # 明确指定允许的头部
)


# 健康检查端点
@app.get("/")
async def root():
    """根路径 - 健康检查"""
    return {
        "message": f"Welcome to {settings.app_name}",
        "version": settings.app_version,
        "status": "healthy",
        "debug": settings.debug,
    }


@app.get("/health")
async def health_check():
    """详细的健康检查"""
    # 检查数据库连接状态而不暴露敏感信息
    db_status = "healthy"
    try:
        from app.core.db import test_db_connection
        db_healthy = await test_db_connection()
        db_status = "healthy" if db_healthy else "unhealthy"
    except Exception:
        db_status = "error"

    return {
        "status": "healthy",
        "app_name": settings.app_name,
        "version": settings.app_version,
        "database_connected": db_status,
        "debug_mode": settings.debug,
    }


# API 路由将在后续添加
# from app.api.v1.api import api_router
# app.include_router(api_router, prefix=settings.api_v1_str)


if __name__ == "__main__":
    import uvicorn

    print("🔧 启动开发服务器...")
    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=8000,
        reload=settings.debug,
        log_level="debug" if settings.debug else "info",
    )