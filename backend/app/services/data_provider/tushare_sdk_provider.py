#!/usr/bin/env python3
"""
基于 Tushare SDK 的数据提供者
遵循 TDD 原则，提供稳定、可靠的 Tushare SDK 封装接口
"""

import time
import random
from typing import Optional, Dict, Any, Tuple, List, Union
from pathlib import Path
import pandas as pd

# 加载环境变量
try:
    from dotenv import load_dotenv
    # 正确的 .env 文件路径（ValueGuard 根目录）
    env_path = Path(__file__).parent.parent.parent.parent / ".env"
    if env_path.exists():
        load_dotenv(env_path)
        print(f"✅ 加载环境变量: {env_path}")
    else:
        print(f"❌ 未找到 .env 文件: {env_path}")
except ImportError:
    pass


class TushareSDKRateLimiter:
    """Tushare SDK 调用频率控制器"""

    def __init__(self, calls_per_minute: int = 60):
        self.calls_per_minute = calls_per_minute
        self.call_times = []

    def wait_if_needed(self):
        """如有必要，等待直到可以进行下一次调用"""
        now = time.time()
        # 移除一分钟之前的调用记录
        self.call_times = [t for t in self.call_times if now - t < 60]

        if len(self.call_times) >= self.calls_per_minute:
            # 计算需要等待的时间
            oldest_call = min(self.call_times)
            wait_time = 60 - (now - oldest_call)
            if wait_time > 0:
                time.sleep(wait_time + random.uniform(0.1, 0.5))  # 添加随机抖动

        self.call_times.append(now)


class TushareSDKProvider:
    """基于 Tushare SDK 的数据提供者"""

    def __init__(self, token: Optional[str] = None, rate_limit: int = 60):
        """
        初始化 Tushare SDK 数据提供者

        Args:
            token: Tushare API token，如果不提供则从环境变量读取
            rate_limit: 每分钟最大调用次数
        """
        self.token = token or self._load_token_from_env()
        self.pro = None
        self.rate_limiter = TushareSDKRateLimiter(rate_limit)

        if not self.token:
            raise ValueError("Tushare token 未设置，请检查环境变量 TUSHARE_TOKEN")

        self._initialize_sdk()

    def _load_token_from_env(self) -> Optional[str]:
        """从环境变量加载 token"""
        import os
        return os.getenv('TUSHARE_TOKEN')

    def _initialize_sdk(self):
        """初始化 Tushare SDK"""
        try:
            import tushare as ts
            ts.set_token(self.token)
            self.pro = ts.pro_api()
        except ImportError:
            raise ImportError("请安装 tushare SDK: pip install tushare")
        except Exception as e:
            raise RuntimeError(f"Tushare SDK 初始化失败: {e}")

    def _call_api_with_retry(self, api_func: callable, max_retries: int = 3, **kwargs) -> Tuple[bool, Optional[pd.DataFrame], str]:
        """
        带重试机制的 API 调用

        Args:
            api_func: API 函数
            max_retries: 最大重试次数
            **kwargs: API 参数

        Returns:
            Tuple[成功状态, 数据, 消息]
        """
        for attempt in range(max_retries + 1):
            try:
                # 频率控制
                self.rate_limiter.wait_if_needed()

                # 调用 API
                df = api_func(**kwargs)

                if df is not None and not df.empty:
                    return True, df, f"API 调用成功，获取到 {len(df)} 条记录"
                else:
                    return True, pd.DataFrame(), "API 调用成功，但未获取到数据"

            except Exception as e:
                error_msg = str(e)

                # 检查是否是权限或积分问题
                if any(keyword in error_msg.lower() for keyword in ['权限', '积分', 'permission', 'quota']):
                    return False, None, f"API 权限不足或积分不够: {error_msg}"

                # 如果不是最后一次尝试，等待后重试
                if attempt < max_retries:
                    sleep_time = (2 ** attempt) + random.uniform(0.1, 1.0)
                    print(f"⚠️  API 调用失败，{sleep_time:.1f}秒后重试 (第{attempt+1}次): {error_msg}")
                    time.sleep(sleep_time)
                else:
                    return False, None, f"API 调用失败，已达到最大重试次数: {error_msg}"

        return False, None, "未知错误"

    def get_daily_data(self, ts_code: str, start_date: str = None, end_date: str = None) -> Tuple[bool, Optional[pd.DataFrame], str]:
        """
        获取日线行情数据

        Args:
            ts_code: 股票代码 (如: 000001.SZ)
            start_date: 开始日期 (YYYYMMDD)
            end_date: 结束日期 (YYYYMMDD)

        Returns:
            Tuple[成功状态, 日线数据, 消息]
        """
        params = {'ts_code': ts_code}
        if start_date:
            params['start_date'] = start_date
        if end_date:
            params['end_date'] = end_date

        return self._call_api_with_retry(self.pro.daily, **params)

    def get_multiple_stocks_daily(self, ts_codes: Union[str, List[str]], start_date: str = None, end_date: str = None) -> Tuple[bool, Optional[pd.DataFrame], str]:
        """
        获取多只股票的日线行情数据

        Args:
            ts_codes: 股票代码，可以是字符串（逗号分隔）或列表
            start_date: 开始日期 (YYYYMMDD)
            end_date: 结束日期 (YYYYMMDD)

        Returns:
            Tuple[成功状态, 日线数据, 消息]
        """
        if isinstance(ts_codes, list):
            ts_code_str = ','.join(ts_codes)
        else:
            ts_code_str = ts_codes

        return self.get_daily_data(ts_code_str, start_date, end_date)

    def get_stock_basic(self, ts_code: str = None, exchange: str = None, list_status: str = None, limit: int = None) -> Tuple[bool, Optional[pd.DataFrame], str]:
        """
        获取股票基本信息

        Args:
            ts_code: 股票代码 (如: 000001.SZ)
            exchange: 交易所 (SSE/上交所, SZSE/深交所)
            list_status: 上市状态 (L-上市, D-退市, P-暂停)
            limit: 限制返回条数

        Returns:
            Tuple[成功状态, 股票基本信息, 消息]
        """
        params = {}
        if ts_code:
            params['ts_code'] = ts_code
        if exchange:
            params['exchange'] = exchange
        if list_status:
            params['list_status'] = list_status

        success, data, msg = self._call_api_with_retry(self.pro.stock_basic, **params)

        # 应用限制
        if success and data is not None and limit and len(data) > limit:
            data = data.head(limit)
            msg += f"（已限制为前{limit}条）"

        return success, data, msg

    def get_realtime_quotes(self, ts_codes: Union[str, List[str]]) -> Tuple[bool, Optional[pd.DataFrame], str]:
        """
        获取实时行情数据

        Args:
            ts_codes: 股票代码，可以是字符串（逗号分隔）或列表

        Returns:
            Tuple[成功状态, 实时行情数据, 消息]
        """
        if isinstance(ts_codes, list):
            ts_code_str = ','.join(ts_codes)
        else:
            ts_code_str = ts_codes

        return self._call_api_with_retry(self.pro.get_realtime_quotes, ts_code=ts_code_str)

    def test_connection(self) -> Tuple[bool, str]:
        """
        测试 API 连接

        Returns:
            Tuple[成功状态, 消息]
        """
        try:
            # 使用股票基本信息接口测试连接
            success, data, msg = self.get_stock_basic(limit=1)
            if success:
                return True, f"连接测试成功: {msg}"
            else:
                return False, f"连接测试失败: {msg}"
        except Exception as e:
            return False, f"连接测试异常: {e}"

    def get_stock_info_summary(self, ts_code: str) -> Dict[str, Any]:
        """
        获取股票信息摘要

        Args:
            ts_code: 股票代码

        Returns:
            Dict: 股票信息摘要
        """
        summary = {
            'ts_code': ts_code,
            'basic_info': None,
            'latest_data': None,
            'error': None
        }

        try:
            # 获取基本信息
            success, basic_data, msg = self.get_stock_basic(ts_code=ts_code)
            if success and not basic_data.empty:
                summary['basic_info'] = basic_data.iloc[0].to_dict()
            else:
                summary['error'] = f"获取基本信息失败: {msg}"

            # 获取最新日线数据
            success, daily_data, msg = self.get_daily_data(ts_code, end_date='20241231')  # 获取到最新日期的数据
            if success and not daily_data.empty:
                summary['latest_data'] = daily_data.sort_values('trade_date', ascending=False).iloc[0].to_dict()
            elif not summary['error']:
                summary['error'] = f"获取最新数据失败: {msg}"

        except Exception as e:
            summary['error'] = f"获取股票信息异常: {e}"

        return summary


# 便捷函数
def create_tushare_sdk_provider(token: Optional[str] = None, rate_limit: int = 60) -> TushareSDKProvider:
    """
    创建 Tushare SDK 数据提供者实例

    Args:
        token: API token，如果不提供则从环境变量读取
        rate_limit: 每分钟调用限制

    Returns:
        TushareSDKProvider 实例
    """
    return TushareSDKProvider(token=token, rate_limit=rate_limit)


if __name__ == "__main__":
    # 简单测试
    print("🔍 测试 Tushare SDK 数据提供者")
    print("=" * 40)

    try:
        provider = create_tushare_sdk_provider()

        # 测试连接
        success, msg = provider.test_connection()
        print(f"连接测试: {'✅' if success else '❌'} {msg}")

        if success:
            # 获取股票基本信息
            success, data, msg = provider.get_stock_basic('600519.SH')
            if success and not data.empty:
                print(f"✅ 获取股票信息成功: {len(data)} 条记录")
                print(f"   股票代码: {data.iloc[0]['ts_code']}, 股票名称: {data.iloc[0]['name']}")
            else:
                print(f"❌ 获取股票信息失败: {msg}")

            # 获取日线数据
            success, data, msg = provider.get_daily_data('000001.SZ', '20241101', '20241105')
            if success and not data.empty:
                print(f"✅ 获取日线数据成功: {len(data)} 条记录")
                latest = data.sort_values('trade_date', ascending=False).iloc[0]
                print(f"   最新交易日: {latest['trade_date']}, 收盘价: {latest['close']}")
            else:
                print(f"❌ 获取日线数据失败: {msg}")

    except Exception as e:
        print(f"❌ 初始化失败: {e}")
        import traceback
        traceback.print_exc()