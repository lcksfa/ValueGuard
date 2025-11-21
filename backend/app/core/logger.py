#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
日志配置模块
使用 structlog 进行结构化日志记录
"""

import logging
import sys
from typing import Any, Dict

import structlog
from structlog.stdlib import LoggerFactory


def configure_logging(debug: bool = False) -> None:
    """配置结构化日志"""

    # 配置 structlog 处理器
    processors = [
        structlog.stdlib.filter_by_level,
        structlog.stdlib.add_logger_name,
        structlog.stdlib.add_log_level,
        structlog.stdlib.PositionalArgumentsFormatter(),
        structlog.processors.TimeStamper(fmt="iso"),
        structlog.processors.StackInfoRenderer(),
        structlog.processors.format_exc_info,
        structlog.processors.UnicodeDecoder(),
    ]

    if debug:
        # 开发环境：美化输出
        processors.append(
            structlog.dev.ConsoleRenderer(colors=True)
        )
    else:
        # 生产环境：JSON 格式
        processors.append(
            structlog.processors.JSONRenderer()
        )

    structlog.configure(
        processors=processors,
        wrapper_class=structlog.stdlib.BoundLogger,
        logger_factory=LoggerFactory(),
        cache_logger_on_first_use=True,
    )

    # 配置标准库 logging
    logging.basicConfig(
        format="%(message)s",
        stream=sys.stdout,
        level=logging.DEBUG if debug else logging.INFO,
    )


# 创建日志记录器
logger = structlog.get_logger()


def log_application_event(event_name: str, **kwargs: Any) -> None:
    """记录应用事件"""
    logger.info(event_name, **kwargs)


def log_error(error: Exception, context: Dict[str, Any] | None = None) -> None:
    """记录错误信息"""
    logger.error(
        "Application error occurred",
        error_type=type(error).__name__,
        error_message=str(error),
        context=context or {},
        exc_info=True
    )


def log_security_event(event_name: str, **kwargs: Any) -> None:
    """记录安全相关事件"""
    logger.warning(
        f"Security event: {event_name}",
        event_category="security",
        **kwargs
    )