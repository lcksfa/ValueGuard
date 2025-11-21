#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
数据库连接和会话管理模块
"""

from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine
from sqlalchemy.orm import sessionmaker
from sqlmodel import SQLModel

from app.core.config import settings


# 创建异步数据库引擎
# 注意：SQLite 需要使用 aiosqlite 驱动
if settings.get_database_url().startswith("sqlite"):
    # SQLite 异步配置
    database_url = settings.get_database_url().replace("sqlite://", "sqlite+aiosqlite://")
else:
    # PostgreSQL 配置
    database_url = settings.get_database_url().replace(
        "postgresql://", "postgresql+asyncpg://"
    )

engine = create_async_engine(
    database_url,
    echo=settings.debug,  # 开发环境下打印SQL语句
    future=True,
    # 连接池配置
    pool_pre_ping=True,
    pool_recycle=3600,
    pool_size=10,
    max_overflow=20,
)

# 创建异步会话工厂
AsyncSessionLocal = sessionmaker(
    engine,
    class_=AsyncSession,
    expire_on_commit=False,
    autocommit=False,
    autoflush=False,
)


async def get_session() -> AsyncSession:
    """获取数据库会话的依赖注入函数"""
    async with AsyncSessionLocal() as session:
        try:
            yield session
        except Exception:
            await session.rollback()
            raise
        finally:
            await session.close()


async def create_db_and_tables():
    """创建数据库表"""
    async with engine.begin() as conn:
        # 导入所有模型以确保它们被注册
        from app.models import SQLMODEL_MODELS

        # 创建所有表
        await conn.run_sync(SQLModel.metadata.create_all)

        print("✅ 数据库表创建成功")
        print(f"📊 已创建 {len(SQLMODEL_MODELS)} 个表:")
        for model in SQLMODEL_MODELS:
            print(f"  - {model.__tablename__}")


async def drop_db_and_tables():
    """删除所有数据库表（仅用于开发环境）"""
    if not settings.debug:
        raise RuntimeError("❌ 仅在开发环境下允许删除数据库表")

    async with engine.begin() as conn:
        await conn.run_sync(SQLModel.metadata.drop_all)
        print("⚠️ 所有数据库表已删除")


# 测试数据库连接
async def test_db_connection():
    """测试数据库连接"""
    try:
        from sqlalchemy import text
        async with engine.begin() as conn:
            await conn.execute(text("SELECT 1"))
        from app.core.logger import log_application_event
        log_application_event("Database connection successful")
        return True
    except ConnectionError as e:
        from app.core.logger import log_error
        log_error(e, {"operation": "database_connection_test", "error_type": "ConnectionError"})
        return False
    except Exception as e:
        from app.core.logger import log_error
        log_error(e, {"operation": "database_connection_test", "error_type": "UnknownError"})
        raise


if __name__ == "__main__":
    import asyncio

    async def main():
        print("🔍 测试数据库配置...")
        print(f"📡 数据库URL: {settings.get_database_url()}")

        # 测试连接
        if await test_db_connection():
            # 创建表
            await create_db_and_tables()

    asyncio.run(main())