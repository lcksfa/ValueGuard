#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
应用程序配置模块
读取环境变量并配置数据库连接等
"""

import os
from typing import Optional
from pydantic_settings import BaseSettings
from pydantic import validator, Field


class Settings(BaseSettings):
    """应用配置类"""

    # 应用基础配置
    app_name: str = "ValueGuard Backend"
    app_version: str = "0.1.0"
    debug: bool = False

    # 数据库配置
    # 优先使用环境变量，否则使用默认的 SQLite 开发配置
    database_url: str = os.getenv(
        "DATABASE_URL",
        "sqlite:///./valueguard.db"
    )

    # PostgreSQL 配置 (如果使用 PostgreSQL)
    postgres_host: str = os.getenv("POSTGRES_HOST", "localhost")
    postgres_port: int = int(os.getenv("POSTGRES_PORT", "5432"))
    postgres_user: str = os.getenv("POSTGRES_USER", "valueguard")
    postgres_password: str = os.getenv("POSTGRES_PASSWORD", "password")
    postgres_db: str = os.getenv("POSTGRES_DB", "valueguard")

    # API 配置
    api_v1_str: str = "/api/v1"

    # 外部 API 配置
    tushare_token: Optional[str] = os.getenv("TUSHARE_TOKEN")
    openai_api_key: Optional[str] = os.getenv("OPENAI_API_KEY")

    # Redis 配置 (用于 Celery)
    redis_url: str = os.getenv("REDIS_URL", "redis://localhost:6379")

    # 安全配置
    secret_key: str = Field(..., description="应用密钥，必须设置")
    access_token_expire_minutes: int = Field(default=30, description="访问令牌过期时间(分钟)")

    @validator('secret_key')
    def validate_secret_key(cls, v):
        if not v:
            raise ValueError('SECRET_KEY 环境变量是必需的')
        if len(v) < 32:
            raise ValueError('SECRET_KEY 长度必须至少32个字符')
        return v

    @validator('app_version')
    def validate_app_version(cls, v):
        if not v:
            raise ValueError('应用版本号不能为空')
        return v

    class Config:
        env_file = ".env"
        case_sensitive = False

    def get_database_url(self) -> str:
        """获取完整的数据库连接URL"""
        # 如果已配置完整的 DATABASE_URL，直接使用
        if self.database_url and self.database_url != "sqlite:///./valueguard.db":
            return self.database_url

        # 否则根据 PostgreSQL 配置构建 URL
        if self.postgres_host and self.postgres_host != "localhost":
            return (
                f"postgresql://{self.postgres_user}:{self.postgres_password}@"
                f"{self.postgres_host}:{self.postgres_port}/{self.postgres_db}"
            )

        # 默认使用 SQLite
        return self.database_url


# 创建全局配置实例
settings = Settings()