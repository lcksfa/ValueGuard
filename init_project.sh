#!/bin/bash

# 创建根目录
mkdir -p ValueGuard
cd ValueGuard

# 创建后端结构
mkdir -p backend/app/{core,models,api/v1/endpoints,services/data_provider,agents/{prompts,tools,graphs},tasks}
mkdir -p backend/migrations

# 创建后端基础文件
touch backend/pyproject.toml
touch backend/app/__init__.py
touch backend/app/main.py
touch backend/app/core/{config.py,db.py}

# 创建前端结构 (假设后续用 vite init，这里先建文件夹)
mkdir -p frontend/src/{api,components/{ui,charts,business},hooks,lib,stores,pages}

# 创建环境配置
touch .env
touch .gitignore
touch docker-compose.yml
touch CLAUDE.md

echo "ValueGuard 目录结构初始化完成！"
