#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
ValueGuard API 手工测试脚本
测试所有可用的API接口
"""

import json
import time
import requests
from typing import Dict, Any, Optional
from datetime import datetime


class APITester:
    """API测试类"""

    def __init__(self, base_url: str = "http://localhost:8001"):
        self.base_url = base_url
        self.session = requests.Session()
        self.session.headers.update({
            'Content-Type': 'application/json',
            'Accept': 'application/json',
        })

    def print_result(self, test_name: str, response: requests.Response) -> None:
        """格式化打印测试结果"""
        print(f"\n{'='*60}")
        print(f"🧪 测试: {test_name}")
        print(f"📡 URL: {response.url}")
        print(f"📊 状态码: {response.status_code}")

        try:
            data = response.json()
            print(f"📝 响应数据:")
            print(json.dumps(data, indent=2, ensure_ascii=False))
        except json.JSONDecodeError:
            print(f"📝 响应内容: {response.text}")

        print(f"⏱️  响应时间: {response.elapsed.total_seconds():.3f}秒")

    def print_error(self, test_name: str, error: Exception) -> None:
        """格式化打印错误信息"""
        print(f"\n{'='*60}")
        print(f"❌ 测试失败: {test_name}")
        print(f"🚨 错误: {str(error)}")

    def test_health_check(self) -> bool:
        """测试健康检查接口"""
        try:
            response = self.session.get(f"{self.base_url}/")
            self.print_result("根路径健康检查", response)
            return response.status_code == 200
        except Exception as e:
            self.print_error("根路径健康检查", e)
            return False

    def test_detailed_health_check(self) -> bool:
        """测试详细健康检查接口"""
        try:
            response = self.session.get(f"{self.base_url}/health")
            self.print_result("详细健康检查", response)
            return response.status_code == 200
        except Exception as e:
            self.print_error("详细健康检查", e)
            return False

    def test_api_docs(self) -> bool:
        """测试API文档接口"""
        try:
            # 测试Swagger UI
            response = self.session.get(f"{self.base_url}/docs")
            self.print_result("Swagger UI文档", response)

            # 测试ReDoc
            response = self.session.get(f"{self.base_url}/redoc")
            self.print_result("ReDoc文档", response)
            return True
        except Exception as e:
            self.print_error("API文档测试", e)
            return False

    def test_cors_headers(self) -> bool:
        """测试CORS头部"""
        try:
            # 使用OPTIONS请求测试CORS
            response = self.session.options(f"{self.base_url}/")

            cors_headers = {
                'Access-Control-Allow-Origin': response.headers.get('Access-Control-Allow-Origin'),
                'Access-Control-Allow-Methods': response.headers.get('Access-Control-Allow-Methods'),
                'Access-Control-Allow-Headers': response.headers.get('Access-Control-Allow-Headers'),
            }

            print(f"\n{'='*60}")
            print(f"🧪 测试: CORS头部检查")
            print(f"📝 CORS配置:")
            for key, value in cors_headers.items():
                print(f"  {key}: {value}")

            return response.status_code in [200, 405]  # 405 is also OK for OPTIONS
        except Exception as e:
            self.print_error("CORS头部测试", e)
            return False

    def test_invalid_endpoint(self) -> bool:
        """测试无效端点"""
        try:
            response = self.session.get(f"{self.base_url}/nonexistent")
            self.print_result("无效端点测试", response)
            return response.status_code == 404
        except Exception as e:
            self.print_error("无效端点测试", e)
            return False

    def test_server_info(self) -> bool:
        """测试服务器信息"""
        try:
            response = self.session.get(f"{self.base_url}/")
            data = response.json()

            print(f"\n{'='*60}")
            print(f"🧪 测试: 服务器信息检查")
            print(f"📝 服务器信息:")
            print(f"  应用名称: {data.get('app_name', 'N/A')}")
            print(f"  版本: {data.get('version', 'N/A')}")
            print(f"  状态: {data.get('status', 'N/A')}")
            print(f"  调试模式: {data.get('debug', 'N/A')}")

            return True
        except Exception as e:
            self.print_error("服务器信息测试", e)
            return False

    def run_all_tests(self) -> None:
        """运行所有测试"""
        print("🚀 开始 ValueGuard API 测试")
        print(f"📍 目标服务器: {self.base_url}")
        print(f"⏰ 开始时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")

        tests = [
            ("健康检查", self.test_health_check),
            ("详细健康检查", self.test_detailed_health_check),
            ("API文档", self.test_api_docs),
            ("CORS配置", self.test_cors_headers),
            ("服务器信息", self.test_server_info),
            ("无效端点", self.test_invalid_endpoint),
        ]

        results = []
        total_start_time = time.time()

        for test_name, test_func in tests:
            start_time = time.time()
            try:
                result = test_func()
                end_time = time.time()
                results.append({
                    'name': test_name,
                    'success': result,
                    'duration': end_time - start_time
                })
            except Exception as e:
                end_time = time.time()
                results.append({
                    'name': test_name,
                    'success': False,
                    'duration': end_time - start_time,
                    'error': str(e)
                })

        # 打印测试总结
        total_duration = time.time() - total_start_time
        self.print_summary(results, total_duration)

    def print_summary(self, results: list, total_duration: float) -> None:
        """打印测试总结"""
        print(f"\n{'='*60}")
        print(f"📊 测试总结")
        print(f"{'='*60}")

        passed = sum(1 for r in results if r['success'])
        total = len(results)

        print(f"✅ 通过: {passed}/{total}")
        print(f"❌ 失败: {total - passed}/{total}")
        print(f"⏱️  总耗时: {total_duration:.3f}秒")

        print(f"\n📋 详细结果:")
        for result in results:
            status = "✅" if result['success'] else "❌"
            print(f"  {status} {result['name']}: {result['duration']:.3f}秒")
            if not result['success'] and 'error' in result:
                print(f"     错误: {result['error']}")

        if passed == total:
            print(f"\n🎉 所有测试通过！API服务运行正常。")
        else:
            print(f"\n⚠️  部分测试失败，请检查API服务状态。")

    def interactive_mode(self) -> None:
        """交互式测试模式"""
        print(f"\n{'='*60}")
        print(f"🎮 交互式测试模式")
        print(f"📍 目标服务器: {self.base_url}")
        print(f"可用命令:")
        print(f"  1 - 健康检查")
        print(f"  2 - 详细健康检查")
        print(f"  3 - API文档")
        print(f"  4 - CORS配置")
        print(f"  5 - 服务器信息")
        print(f"  6 - 无效端点")
        print(f"  all - 运行所有测试")
        print(f"  quit - 退出")

        while True:
            try:
                command = input(f"\n🔧 请输入命令: ").strip().lower()

                if command == 'quit' or command == 'q':
                    print("👋 再见！")
                    break
                elif command == '1':
                    self.test_health_check()
                elif command == '2':
                    self.test_detailed_health_check()
                elif command == '3':
                    self.test_api_docs()
                elif command == '4':
                    self.test_cors_headers()
                elif command == '5':
                    self.test_server_info()
                elif command == '6':
                    self.test_invalid_endpoint()
                elif command == 'all':
                    self.run_all_tests()
                else:
                    print("❌ 无效命令，请重新输入")

            except KeyboardInterrupt:
                print("\n👋 再见！")
                break
            except Exception as e:
                print(f"❌ 错误: {e}")


def main():
    """主函数"""
    import sys

    # 解析命令行参数
    base_url = "http://localhost:8001"
    interactive = False

    if len(sys.argv) > 1:
        if sys.argv[1] == "--interactive" or sys.argv[1] == "-i":
            interactive = True
        elif sys.argv[1].startswith("http"):
            base_url = sys.argv[1]

    if len(sys.argv) > 2 and (sys.argv[2] == "--interactive" or sys.argv[2] == "-i"):
        interactive = True

    # 创建测试器
    tester = APITester(base_url)

    # 连接测试
    try:
        response = tester.session.get(f"{base_url}/", timeout=5)
        if response.status_code != 200:
            print(f"❌ 无法连接到服务器 {base_url}")
            print(f"请确保服务器正在运行，或使用正确的URL")
            sys.exit(1)
    except requests.exceptions.ConnectionError:
        print(f"❌ 无法连接到服务器 {base_url}")
        print(f"请确保服务器正在运行")
        print(f"启动命令:")
        print(f"DATABASE_URL=\"sqlite:///./valueguard.db\" \\")
        print(f"DEBUG=true \\")
        print(f"SECRET_KEY=\"your-32-char-secret-key\" \\")
        print(f"uv run uvicorn app.main:app --host 0.0.0.0 --port 8001")
        sys.exit(1)
    except Exception as e:
        print(f"❌ 连接错误: {e}")
        sys.exit(1)

    print(f"✅ 成功连接到服务器: {base_url}")

    if interactive:
        tester.interactive_mode()
    else:
        tester.run_all_tests()


if __name__ == "__main__":
    main()