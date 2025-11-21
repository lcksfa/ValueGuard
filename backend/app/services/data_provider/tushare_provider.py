#!/usr/bin/env python3
"""
Tushare 数据提供者
遵循 TDD 原则，提供稳定、可靠的 Tushare API 调用接口
"""

import json
import time
import random
from typing import Optional, Dict, Any, Tuple, List
from pathlib import Path
from urllib.request import urlopen, Request
from urllib.parse import urlencode
from urllib.error import URLError

# 加载环境变量
try:
    from dotenv import load_dotenv
    # 正确的 .env 文件路径（ValueGuard 根目录）
    env_path = Path(__file__).parent.parent.parent.parent / ".env"
    if env_path.exists():
        load_dotenv(env_path)
except ImportError:
    pass


class TushareRateLimiter:
    """Tushare API 调用频率控制器"""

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


class TushareProvider:
    """Tushare 数据提供者"""

    def __init__(self, token: Optional[str] = None, rate_limit: int = 60):
        """
        初始化 Tushare 数据提供者

        Args:
            token: Tushare API token，如果不提供则从环境变量读取
            rate_limit: 每分钟最大调用次数
        """
        self.token = token or self._load_token_from_env()
        self.api_url = "https://api.tushare.pro"
        self.rate_limiter = TushareRateLimiter(rate_limit)

        if not self.token:
            raise ValueError("Tushare token 未设置，请检查环境变量 TUSHARE_TOKEN")

    def _load_token_from_env(self) -> Optional[str]:
        """从环境变量加载 token"""
        import os
        return os.getenv('TUSHARE_TOKEN')

    def _make_request(self, api_name: str, params: Dict[str, Any]) -> Tuple[bool, Any, str]:
        """
        发起 API 请求

        Args:
            api_name: API 名称
            params: API 参数

        Returns:
            Tuple[成功状态, 数据/错误信息, 消息]
        """
        # 频率控制
        self.rate_limiter.wait_if_needed()

        # 准备请求数据
        request_data = {
            'api_name': api_name,
            'token': self.token,
            'params': params
        }

        try:
            # 尝试 JSON POST 方式
            post_data = json.dumps(request_data).encode('utf-8')
            req = Request(self.api_url, data=post_data, headers={
                'Content-Type': 'application/json',
                'User-Agent': 'ValueGuard-TushareProvider/1.0'
            })

            response = urlopen(req, timeout=30)
            if response.status == 200:
                response_text = response.read().decode()
                data = json.loads(response_text)
                return self._parse_response(data)

        except Exception as json_error:
            # 备用方案：尝试表单 POST 方式
            try:
                form_data = urlencode({
                    'api_name': api_name,
                    'token': self.token,
                    'params': json.dumps(params)
                }).encode('utf-8')

                req_form = Request(self.api_url, data=form_data, headers={
                    'Content-Type': 'application/x-www-form-urlencoded',
                    'User-Agent': 'ValueGuard-TushareProvider/1.0'
                })

                response = urlopen(req_form, timeout=30)
                if response.status == 200:
                    response_text = response.read().decode()
                    data = json.loads(response_text)
                    return self._parse_response(data)

            except Exception as form_error:
                return False, None, f"API 调用失败 (JSON: {json_error}, Form: {form_error})"

        return False, None, "网络请求失败"

    def _parse_response(self, data: Dict[str, Any]) -> Tuple[bool, Any, str]:
        """
        解析 API 响应

        Args:
            data: API 响应数据

        Returns:
            Tuple[成功状态, 数据, 消息]
        """
        if not data.get('request_id'):
            return False, None, "响应格式异常"

        code = data.get('code', -1)
        if code == 0:
            # 成功响应
            data_section = data.get('data')
            return True, data_section, "API 调用成功"
        else:
            # 错误响应
            error_msg = data.get('msg', f'API 错误 {code}')

            # 特殊错误处理
            if code == 40203:
                error_msg += " (积分不足或无访问权限)"
            elif code == 40200:
                error_msg += " (Token 无效)"
            elif code == 40201:
                error_msg += " (Token 已过期)"
            elif code == 40202:
                error_msg += " (调用频率过高)"

            return False, None, error_msg

    def get_trade_calendar(self, exchange: str = 'SSE', start_date: str = None, end_date: str = None) -> Tuple[bool, Optional[List], str]:
        """
        获取交易日历

        Args:
            exchange: 交易所 (SSE/上交所, SZSE/深交所)
            start_date: 开始日期 (YYYYMMDD)
            end_date: 结束日期 (YYYYMMDD)

        Returns:
            Tuple[成功状态, 交易日历数据, 消息]
        """
        params = {'exchange': exchange}
        if start_date:
            params['start_date'] = start_date
        if end_date:
            params['end_date'] = end_date

        success, data, msg = self._make_request('trade_cal', params)

        if success and data and 'items' in data:
            return True, data['items'], msg
        else:
            return success, None if not success else [], msg

    def get_stock_basic(self, ts_code: str = None, exchange: str = None) -> Tuple[bool, Optional[List], str]:
        """
        获取股票基本信息

        Args:
            ts_code: 股票代码 (如: 600519.SH)
            exchange: 交易所

        Returns:
            Tuple[成功状态, 股票基本信息, 消息]
        """
        params = {}
        if ts_code:
            params['ts_code'] = ts_code
        if exchange:
            params['exchange'] = exchange

        success, data, msg = self._make_request('stock_basic', params)

        if success and data and 'items' in data:
            return True, data['items'], msg
        else:
            return success, None if not success else [], msg

    def get_daily_data(self, ts_code: str, start_date: str = None, end_date: str = None) -> Tuple[bool, Optional[List], str]:
        """
        获取日线行情数据

        Args:
            ts_code: 股票代码 (如: 600519.SH)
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

        success, data, msg = self._make_request('daily', params)

        if success and data and 'items' in data:
            return True, data['items'], msg
        else:
            return success, None if not success else [], msg

    def test_connection(self) -> Tuple[bool, str]:
        """
        测试 API 连接

        Returns:
            Tuple[成功状态, 消息]
        """
        success, data, msg = self._make_request('trade_cal', {
            'exchange': 'SSE',
            'start_date': '20240101',
            'end_date': '20240105'
        })

        if success:
            return True, f"连接测试成功，{msg}"
        else:
            return False, f"连接测试失败：{msg}"


# 便捷函数
def create_tushare_provider(token: Optional[str] = None, rate_limit: int = 60) -> TushareProvider:
    """
    创建 Tushare 数据提供者实例

    Args:
        token: API token，如果不提供则从环境变量读取
        rate_limit: 每分钟调用限制

    Returns:
        TushareProvider 实例
    """
    return TushareProvider(token=token, rate_limit=rate_limit)


if __name__ == "__main__":
    # 简单测试
    print("🔍 测试 Tushare 数据提供者")
    print("=" * 40)

    try:
        provider = create_tushare_provider()

        # 测试连接
        success, msg = provider.test_connection()
        print(f"连接测试: {'✅' if success else '❌'} {msg}")

        if success:
            # 获取股票基本信息
            success, data, msg = provider.get_stock_basic('600519.SH')
            if success and data:
                print(f"✅ 获取股票信息成功: {len(data)} 条记录")
                if data:
                    print(f"   股票代码: {data[0][0]}, 股票名称: {data[0][1]}")
            else:
                print(f"❌ 获取股票信息失败: {msg}")

    except Exception as e:
        print(f"❌ 初始化失败: {e}")