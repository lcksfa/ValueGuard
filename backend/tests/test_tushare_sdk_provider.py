#!/usr/bin/env python3
"""
Tushare SDK 数据提供者测试用例
遵循 TDD 原则，测试 TushareSDKProvider 的各项功能
"""

import pytest
import os
import time
import pandas as pd
from unittest.mock import Mock, patch, MagicMock
from typing import Optional, Tuple, Any, List, Union

# 导入待测试的模块
import sys
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.services.data_provider.tushare_sdk_provider import (
    TushareSDKProvider,
    TushareSDKRateLimiter,
    create_tushare_sdk_provider
)


class TestTushareSDKRateLimiter:
    """测试 Tushare SDK 调用频率控制器"""

    def test_sdk_rate_limiter_initialization(self):
        """测试 SDK 频率限制器初始化"""
        limiter = TushareSDKRateLimiter(calls_per_minute=120)
        assert limiter.calls_per_minute == 120
        assert len(limiter.call_times) == 0

    def test_sdk_rate_limiter_multiple_calls(self):
        """测试多次调用的频率限制"""
        limiter = TushareSDKRateLimiter(calls_per_minute=2)

        # 快速连续调用
        limiter.wait_if_needed()
        limiter.wait_if_needed()

        # 第三次调用应该触发等待
        start_time = time.time()
        limiter.wait_if_needed()
        elapsed = time.time() - start_time

        # 应该有明显的等待时间
        assert elapsed >= 0.1


class TestTushareSDKProvider:
    """测试 Tushare SDK 数据提供者"""

    @pytest.fixture
    def mock_token(self):
        """模拟 token"""
        return "test_sdk_token_12345"

    @pytest.fixture
    def mock_pro_api(self):
        """模拟 Tushare Pro API"""
        mock_pro = Mock()
        return mock_pro

    @pytest.fixture
    def provider(self, mock_token, mock_pro_api):
        """创建 TushareSDKProvider 实例用于测试"""
        with patch.dict(os.environ, {'TUSHARE_TOKEN': mock_token}):
            with patch('tushare.set_token'):
                with patch('tushare.pro_api', return_value=mock_pro_api):
                    return TushareSDKProvider(token=mock_token, rate_limit=100)

    def test_provider_initialization_with_token(self, mock_token):
        """测试使用 token 初始化 SDK 提供者"""
        with patch('tushare.set_token') as mock_set_token:
            with patch('tushare.pro_api') as mock_pro_api:
                provider = TushareSDKProvider(token=mock_token)

                assert provider.token == mock_token
                assert provider.rate_limiter.calls_per_minute == 60
                mock_set_token.assert_called_once_with(mock_token)
                mock_pro_api.assert_called_once()

    def test_provider_initialization_without_token(self):
        """测试不提供 token 时的初始化"""
        with patch.dict(os.environ, {}, clear=True):
            with pytest.raises(ValueError, match="Tushare token 未设置"):
                TushareSDKProvider()

    def test_provider_initialization_without_tushare_sdk(self, mock_token):
        """测试未安装 Tushare SDK 时的处理"""
        with patch.dict(os.environ, {'TUSHARE_TOKEN': mock_token}):
            with patch('builtins.__import__', side_effect=ImportError("No module named 'tushare'")):
                with pytest.raises(ImportError, match="请安装 tushare SDK"):
                    TushareSDKProvider(token=mock_token)

    def test_load_token_from_env(self):
        """测试从环境变量加载 token"""
        test_token = "env_sdk_token_67890"
        with patch.dict(os.environ, {'TUSHARE_TOKEN': test_token}):
            with patch('tushare.set_token'):
                with patch('tushare.pro_api'):
                    provider = TushareSDKProvider()
                    assert provider.token == test_token

    @patch('time.sleep')
    def test_call_api_with_retry_success(self, mock_sleep, provider, mock_pro_api):
        """测试带重试机制的成功 API 调用"""
        # 模拟成功的 API 响应
        mock_df = pd.DataFrame({
            'ts_code': ['600519.SH'],
            'trade_date': ['20240101'],
            'close': [1800.0]
        })
        mock_pro_api.daily.return_value = mock_df

        success, data, msg = provider._call_api_with_retry(
            mock_pro_api.daily,
            ts_code='600519.SH',
            start_date='20240101'
        )

        assert success is True
        assert isinstance(data, pd.DataFrame)
        assert len(data) == 1
        assert "API 调用成功" in msg
        mock_pro_api.daily.assert_called_once_with(ts_code='600519.SH', start_date='20240101')
        mock_sleep.assert_not_called()  # 成功时不应重试

    @patch('time.sleep')
    def test_call_api_with_retry_success_after_retry(self, mock_sleep, provider, mock_pro_api):
        """测试重试后成功的 API 调用"""
        # 第一次失败，第二次成功
        mock_df = pd.DataFrame({'ts_code': ['000001.SZ'], 'close': [10.0]})
        mock_pro_api.daily.side_effect = [
            Exception("Network timeout"),
            mock_df
        ]

        success, data, msg = provider._call_api_with_retry(
            mock_pro_api.daily,
            ts_code='000001.SZ',
            max_retries=2
        )

        assert success is True
        assert isinstance(data, pd.DataFrame)
        assert len(data) == 1
        assert mock_pro_api.daily.call_count == 2
        assert mock_sleep.call_count == 1  # 应该重试一次

    @patch('time.sleep')
    def test_call_api_with_retry_permission_error(self, mock_sleep, provider, mock_pro_api):
        """测试权限错误的处理"""
        mock_pro_api.daily.side_effect = Exception("权限不足")

        success, data, msg = provider._call_api_with_retry(
            mock_pro_api.daily,
            ts_code='600519.SH'
        )

        assert success is False
        assert data is None
        assert "权限不足或积分不够" in msg
        mock_sleep.assert_not_called()  # 权限错误不应重试

    @patch('time.sleep')
    def test_call_api_with_retry_max_retries_exceeded(self, mock_sleep, provider, mock_pro_api):
        """测试超过最大重试次数"""
        mock_pro_api.daily.side_effect = Exception("Persistent error")

        success, data, msg = provider._call_api_with_retry(
            mock_pro_api.daily,
            ts_code='600519.SH',
            max_retries=2
        )

        assert success is False
        assert data is None
        assert "已达到最大重试次数" in msg
        assert mock_pro_api.daily.call_count == 3  # 初始调用 + 2次重试
        assert mock_sleep.call_count == 2

    def test_get_daily_data(self, provider, mock_pro_api):
        """测试获取日线数据"""
        mock_df = pd.DataFrame({
            'ts_code': ['600519.SH', '600519.SH'],
            'trade_date': ['20240101', '20240102'],
            'close': [1800.0, 1810.0]
        })
        mock_pro_api.daily.return_value = mock_df

        with patch.object(provider, '_call_api_with_retry', return_value=(True, mock_df, "成功")):
            success, data, msg = provider.get_daily_data('600519.SH', '20240101', '20240102')

            assert success is True
            assert isinstance(data, pd.DataFrame)
            assert len(data) == 2

    def test_get_multiple_stocks_daily_list_input(self, provider):
        """测试获取多只股票日线数据（列表输入）"""
        mock_df = pd.DataFrame({
            'ts_code': ['600519.SH', '000001.SZ'],
            'close': [1800.0, 10.0]
        })

        with patch.object(provider, 'get_daily_data', return_value=(True, mock_df, "成功")):
            success, data, msg = provider.get_multiple_stocks_daily(
                ['600519.SH', '000001.SZ'],
                '20240101',
                '20240105'
            )

            assert success is True
            provider.get_daily_data.assert_called_once_with(
                '600519.SH,000001.SZ',
                '20240101',
                '20240105'
            )

    def test_get_multiple_stocks_daily_string_input(self, provider):
        """测试获取多只股票日线数据（字符串输入）"""
        mock_df = pd.DataFrame()

        with patch.object(provider, 'get_daily_data', return_value=(True, mock_df, "成功")):
            success, data, msg = provider.get_multiple_stocks_daily(
                '600519.SH,000001.SZ',
                '20240101',
                '20240105'
            )

            assert success is True
            provider.get_daily_data.assert_called_once_with(
                '600519.SH,000001.SZ',
                '20240101',
                '20240105'
            )

    def test_get_stock_basic(self, provider, mock_pro_api):
        """测试获取股票基本信息"""
        mock_df = pd.DataFrame({
            'ts_code': ['600519.SH', '000001.SZ'],
            'name': ['贵州茅台', '平安银行'],
            'exchange': ['SSE', 'SZSE']
        })
        mock_pro_api.stock_basic.return_value = mock_df

        with patch.object(provider, '_call_api_with_retry', return_value=(True, mock_df, "成功")):
            success, data, msg = provider.get_stock_basic('600519.SH', 'SSE', list_status='L', limit=10)

            assert success is True
            assert isinstance(data, pd.DataFrame)
            assert len(data) == 2

    def test_get_stock_basic_with_limit(self, provider):
        """测试获取股票基本信息（带限制）"""
        mock_df = pd.DataFrame({
            'ts_code': ['stock_' + str(i) for i in range(100)],
            'name': [f'股票_{i}' for i in range(100)]
        })

        with patch.object(provider, '_call_api_with_retry', return_value=(True, mock_df, "成功")):
            success, data, msg = provider.get_stock_basic(limit=5)

            assert success is True
            assert isinstance(data, pd.DataFrame)
            assert len(data) == 5  # 应该被限制为5条

    def test_get_realtime_quotes(self, provider):
        """测试获取实时行情"""
        mock_df = pd.DataFrame({
            'ts_code': ['600519.SH'],
            'name': ['贵州茅台'],
            'price': [1800.0]
        })

        with patch.object(provider, '_call_api_with_retry', return_value=(True, mock_df, "成功")):
            success, data, msg = provider.get_realtime_quotes('600519.SH')

            assert success is True
            assert isinstance(data, pd.DataFrame)

    def test_get_realtime_quotes_list_input(self, provider):
        """测试获取实时行情（列表输入）"""
        mock_df = pd.DataFrame()

        with patch.object(provider, '_call_api_with_retry', return_value=(True, mock_df, "成功")):
            success, data, msg = provider.get_realtime_quotes(['600519.SH', '000001.SZ'])

            assert success is True

    def test_test_connection_success(self, provider):
        """测试连接成功"""
        mock_df = pd.DataFrame({'ts_code': ['600519.SH']})

        with patch.object(provider, 'get_stock_basic', return_value=(True, mock_df, "成功")):
            success, msg = provider.test_connection()

            assert success is True
            assert "连接测试成功" in msg

    def test_test_connection_failure(self, provider):
        """测试连接失败"""
        with patch.object(provider, 'get_stock_basic', return_value=(False, None, "失败")):
            success, msg = provider.test_connection()

            assert success is False
            assert "连接测试失败" in msg

    def test_test_connection_exception(self, provider):
        """测试连接异常"""
        with patch.object(provider, 'get_stock_basic', side_effect=Exception("异常")):
            success, msg = provider.test_connection()

            assert success is False
            assert "连接测试异常" in msg

    def test_get_stock_info_summary_success(self, provider):
        """测试获取股票信息摘要（成功）"""
        mock_basic_df = pd.DataFrame({
            'ts_code': ['600519.SH'],
            'name': ['贵州茅台'],
            'exchange': ['SSE']
        })
        mock_daily_df = pd.DataFrame({
            'ts_code': ['600519.SH'],
            'trade_date': ['20240101'],
            'close': [1800.0],
            'vol': [1000]
        })

        with patch.object(provider, 'get_stock_basic', return_value=(True, mock_basic_df, "成功")):
            with patch.object(provider, 'get_daily_data', return_value=(True, mock_daily_df, "成功")):
                summary = provider.get_stock_info_summary('600519.SH')

                assert summary['ts_code'] == '600519.SH'
                assert summary['basic_info'] is not None
                assert summary['latest_data'] is not None
                assert summary['error'] is None
                assert summary['basic_info']['name'] == '贵州茅台'

    def test_get_stock_info_summary_basic_info_failure(self, provider):
        """测试获取股票信息摘要（基本信息失败）"""
        with patch.object(provider, 'get_stock_basic', return_value=(False, None, "失败")):
            summary = provider.get_stock_info_summary('600519.SH')

            assert summary['ts_code'] == '600519.SH'
            assert summary['basic_info'] is None
            assert summary['latest_data'] is None
            assert "获取基本信息失败" in summary['error']

    def test_get_stock_info_summary_daily_data_failure(self, provider):
        """测试获取股票信息摘要（日线数据失败）"""
        mock_basic_df = pd.DataFrame({'ts_code': ['600519.SH'], 'name': ['贵州茅台']})

        with patch.object(provider, 'get_stock_basic', return_value=(True, mock_basic_df, "成功")):
            with patch.object(provider, 'get_daily_data', return_value=(False, None, "失败")):
                summary = provider.get_stock_info_summary('600519.SH')

                assert summary['ts_code'] == '600519.SH'
                assert summary['basic_info'] is not None
                assert summary['latest_data'] is None
                assert "获取最新数据失败" in summary['error']

    def test_get_stock_info_summary_exception(self, provider):
        """测试获取股票信息摘要（异常）"""
        with patch.object(provider, 'get_stock_basic', side_effect=Exception("测试异常")):
            summary = provider.get_stock_info_summary('600519.SH')

            assert summary['ts_code'] == '600519.SH'
            assert summary['basic_info'] is None
            assert summary['latest_data'] is None
            assert "获取股票信息异常" in summary['error']


class TestCreateTushareSDKProvider:
    """测试便捷函数"""

    def test_create_tushare_sdk_provider(self):
        """测试创建 TushareSDKProvider 实例"""
        mock_token = "test_sdk_token_12345"

        with patch.dict(os.environ, {'TUSHARE_TOKEN': mock_token}):
            with patch('tushare.set_token'):
                with patch('tushare.pro_api'):
                    provider = create_tushare_sdk_provider(token=mock_token, rate_limit=120)

                    assert isinstance(provider, TushareSDKProvider)
                    assert provider.token == mock_token
                    assert provider.rate_limiter.calls_per_minute == 120


class TestIntegration:
    """集成测试（需要真实的 token 和网络连接）"""

    @pytest.mark.integration
    @pytest.mark.skipif(not os.getenv('TUSHARE_TOKEN'), reason="需要真实的 TUSHARE_TOKEN")
    def test_real_sdk_connection(self):
        """测试真实 SDK 连接（需要设置 TUSHARE_TOKEN 环境变量）"""
        token = os.getenv('TUSHARE_TOKEN')

        # 尝试导入 tushare
        try:
            import tushare as ts
        except ImportError:
            pytest.skip("需要安装 tushare SDK: pip install tushare")

        provider = TushareSDKProvider(token=token)

        # 测试连接
        success, msg = provider.test_connection()

        # 如果权限不足，这是正常情况
        if not success and ("权限" in msg or "积分" in msg or "每小时最多" in msg):
            print(f"⚠️  Tushare SDK 权限不足（这是正常的测试结果）: {msg}")
            pytest.skip("Tushare SDK 权限不足，跳过真实连接测试")

        assert success, f"SDK 连接测试失败: {msg}"

        # 测试获取股票基本信息（使用贵州茅台）
        success, data, msg = provider.get_stock_basic('600519.SH')
        if success and not data.empty:
            print(f"✅ SDK 获取到股票信息: {len(data)} 条")
            # 验证返回数据格式
            assert isinstance(data, pd.DataFrame)
            expected_columns = ['ts_code', 'name', 'exchange']
            for col in expected_columns:
                assert col in data.columns, f"缺少列: {col}"

        # 测试获取日线数据
        success, data, msg = provider.get_daily_data('000001.SZ', '20241101', '20241105')
        if success and not data.empty:
            print(f"✅ SDK 获取到日线数据: {len(data)} 条")
            # 验证返回数据格式
            assert isinstance(data, pd.DataFrame)
            expected_columns = ['ts_code', 'trade_date', 'close']
            for col in expected_columns:
                assert col in data.columns, f"缺少列: {col}"


if __name__ == "__main__":
    # 简单的测试运行
    print("🔍 运行 TushareSDKProvider 测试")
    print("=" * 50)

    # 运行特定的测试
    pytest.main([__file__, "-v", "--tb=short"])