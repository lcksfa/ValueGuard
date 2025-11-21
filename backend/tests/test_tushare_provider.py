#!/usr/bin/env python3
"""
Tushare 数据提供者测试用例
遵循 TDD 原则，测试 TushareProvider 的各项功能
"""

import pytest
import os
import time
from unittest.mock import Mock, patch, MagicMock
from typing import Optional, Tuple, Any, List

# 导入待测试的模块
import sys
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.services.data_provider.tushare_provider import (
    TushareProvider,
    TushareRateLimiter,
    create_tushare_provider
)


class TestTushareRateLimiter:
    """测试 Tushare API 调用频率控制器"""

    def test_rate_limiter_initialization(self):
        """测试频率限制器初始化"""
        limiter = TushareRateLimiter(calls_per_minute=30)
        assert limiter.calls_per_minute == 30
        assert len(limiter.call_times) == 0

    def test_rate_limiter_no_wait_needed(self):
        """测试无需等待的情况"""
        limiter = TushareRateLimiter(calls_per_minute=60)
        start_time = time.time()
        limiter.wait_if_needed()
        elapsed = time.time() - start_time
        assert elapsed < 1.0  # 不应该有显著等待

    def test_rate_limiter_waits_when_limit_reached(self):
        """测试达到限制时的等待行为"""
        limiter = TushareRateLimiter(calls_per_minute=1)

        # 快速连续调用两次
        limiter.wait_if_needed()  # 第一次调用应该通过
        start_time = time.time()
        limiter.wait_if_needed()  # 第二次调用应该等待

        # 验证确实等待了（虽然可能很短，因为添加了随机抖动）
        elapsed = time.time() - start_time
        assert elapsed >= 0.1  # 至少有一些等待时间


class TestTushareProvider:
    """测试 Tushare 数据提供者"""

    @pytest.fixture
    def mock_token(self):
        """模拟 token"""
        return "test_token_12345"

    @pytest.fixture
    def provider(self, mock_token):
        """创建 TushareProvider 实例用于测试"""
        with patch.dict(os.environ, {'TUSHARE_TOKEN': mock_token}):
            return TushareProvider(token=mock_token, rate_limit=100)  # 使用较高的限制避免测试慢

    def test_provider_initialization_with_token(self, mock_token):
        """测试使用 token 初始化提供者"""
        provider = TushareProvider(token=mock_token)
        assert provider.token == mock_token
        assert provider.api_url == "https://api.tushare.pro"
        assert provider.rate_limiter.calls_per_minute == 60

    def test_provider_initialization_without_token(self):
        """测试不提供 token 时的初始化"""
        with patch.dict(os.environ, {}, clear=True):
            with pytest.raises(ValueError, match="Tushare token 未设置"):
                TushareProvider()

    def test_load_token_from_env(self):
        """测试从环境变量加载 token"""
        test_token = "env_token_67890"
        with patch.dict(os.environ, {'TUSHARE_TOKEN': test_token}):
            provider = TushareProvider()
            assert provider.token == test_token

    def test_parse_response_success(self, provider):
        """测试解析成功响应"""
        mock_data = {
            'request_id': '1234567890',
            'code': 0,
            'data': {
                'items': [['600519.SH', '贵州茅台']]
            }
        }

        success, data, msg = provider._parse_response(mock_data)

        assert success is True
        assert data == {'items': [['600519.SH', '贵州茅台']]}
        assert msg == "API 调用成功"

    def test_parse_response_error(self, provider):
        """测试解析错误响应"""
        mock_data = {
            'request_id': '1234567890',
            'code': 40203,
            'msg': '积分不足'
        }

        success, data, msg = provider._parse_response(mock_data)

        assert success is False
        assert data is None
        assert "积分不足" in msg
        assert "积分不足或无访问权限" in msg

    def test_parse_response_invalid_format(self, provider):
        """测试解析无效响应格式"""
        mock_data = {'invalid': 'response'}

        success, data, msg = provider._parse_response(mock_data)

        assert success is False
        assert data is None
        assert msg == "响应格式异常"

    @patch('app.services.data_provider.tushare_provider.urlopen')
    def test_make_request_success(self, mock_urlopen, provider):
        """测试成功的 API 请求"""
        # 模拟成功响应
        mock_response = Mock()
        mock_response.status = 200
        mock_response.read.return_value = b'{"request_id":"123","code":0,"data":{"items":[["test","data"]]}}'
        mock_urlopen.return_value = mock_response

        success, data, msg = provider._make_request('test_api', {'param': 'value'})

        assert success is True
        assert data == {'items': [['test', 'data']]}
        assert "API 调用成功" in msg

    @patch('app.services.data_provider.tushare_provider.urlopen')
    def test_make_request_network_error(self, mock_urlopen, provider):
        """测试网络错误"""
        # 第一次调用失败，第二次也失败（备用方案）
        mock_urlopen.side_effect = Exception("Network error")

        success, data, msg = provider._make_request('test_api', {})

        assert success is False
        assert data is None
        # 由于 JSON 和表单方式都失败，应该包含 "API 调用失败"
        assert "API 调用失败" in msg

    def test_get_trade_calendar(self, provider):
        """测试获取交易日历"""
        with patch.object(provider, '_make_request') as mock_request:
            mock_request.return_value = (True, {'items': [['2024', '20240101', '1']]}, "成功")

            success, data, msg = provider.get_trade_calendar('SSE', '20240101', '20240105')

            assert success is True
            assert data == [['2024', '20240101', '1']]
            mock_request.assert_called_once_with('trade_cal', {
                'exchange': 'SSE',
                'start_date': '20240101',
                'end_date': '20240105'
            })

    def test_get_stock_basic(self, provider):
        """测试获取股票基本信息"""
        with patch.object(provider, '_make_request') as mock_request:
            mock_request.return_value = (True, {'items': [['600519.SH', '贵州茅台', ' SSE', '主板']]}, "成功")

            success, data, msg = provider.get_stock_basic('600519.SH', 'SSE')

            assert success is True
            assert data == [['600519.SH', '贵州茅台', ' SSE', '主板']]
            mock_request.assert_called_once_with('stock_basic', {
                'ts_code': '600519.SH',
                'exchange': 'SSE'
            })

    def test_get_daily_data(self, provider):
        """测试获取日线数据"""
        with patch.object(provider, '_make_request') as mock_request:
            mock_request.return_value = (True, {'items': [['600519.SH', '20240101', '1800.0', '1820.0', '1780.0', '1810.0', '10000']]}, "成功")

            success, data, msg = provider.get_daily_data('600519.SH', '20240101', '20240105')

            assert success is True
            assert data == [['600519.SH', '20240101', '1800.0', '1820.0', '1780.0', '1810.0', '10000']]
            mock_request.assert_called_once_with('daily', {
                'ts_code': '600519.SH',
                'start_date': '20240101',
                'end_date': '20240105'
            })

    def test_test_connection_success(self, provider):
        """测试连接成功"""
        with patch.object(provider, '_make_request') as mock_request:
            mock_request.return_value = (True, {'items': []}, "成功")

            success, msg = provider.test_connection()

            assert success is True
            assert "连接测试成功" in msg

    def test_test_connection_failure(self, provider):
        """测试连接失败"""
        with patch.object(provider, '_make_request') as mock_request:
            mock_request.return_value = (False, None, "API 错误")

            success, msg = provider.test_connection()

            assert success is False
            assert "连接测试失败" in msg


class TestCreateTushareProvider:
    """测试便捷函数"""

    def test_create_tushare_provider(self):
        """测试创建 TushareProvider 实例"""
        mock_token = "test_token_12345"

        with patch.dict(os.environ, {'TUSHARE_TOKEN': mock_token}):
            provider = create_tushare_provider(token=mock_token, rate_limit=30)

            assert isinstance(provider, TushareProvider)
            assert provider.token == mock_token
            assert provider.rate_limiter.calls_per_minute == 30


class TestIntegration:
    """集成测试（需要真实的 token 和网络连接）"""

    @pytest.mark.integration
    @pytest.mark.skipif(not os.getenv('TUSHARE_TOKEN'), reason="需要真实的 TUSHARE_TOKEN")
    def test_real_connection(self):
        """测试真实连接（需要设置 TUSHARE_TOKEN 环境变量）"""
        token = os.getenv('TUSHARE_TOKEN')
        provider = TushareProvider(token=token)

        # 测试连接
        success, msg = provider.test_connection()

        # 如果权限不足，这是正常情况
        if not success and ("权限" in msg or "积分" in msg):
            print(f"⚠️  Tushare 权限不足（这是正常的测试结果）: {msg}")
            pytest.skip("Tushare 权限不足，跳过真实连接测试")

        assert success, f"连接测试失败: {msg}"

        # 测试获取股票基本信息（使用贵州茅台）
        success, data, msg = provider.get_stock_basic('600519.SH')
        if success and data:
            print(f"✅ 获取到股票信息: {len(data)} 条")
            # 验证返回数据格式
            assert isinstance(data, list)
            if len(data) > 0:
                assert isinstance(data[0], list)
                assert len(data[0]) >= 2  # 至少包含代码和名称


if __name__ == "__main__":
    # 简单的测试运行
    print("🔍 运行 TushareProvider 测试")
    print("=" * 50)

    # 运行特定的测试
    pytest.main([__file__, "-v", "--tb=short"])