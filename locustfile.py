from locust import HttpUser, task, between, events
import json
import time
import os
import sys
import socket
import platform
from datetime import datetime

# 跨平台适配
class CrossPlatformAdapter:
    @staticmethod
    def get_platform():
        """获取当前操作系统平台"""
        return platform.system()
    
    @staticmethod
    def check_permissions():
        """检查权限"""
        try:
            # 尝试创建临时文件来检查写入权限
            test_file = "test_permission.txt"
            with open(test_file, 'w') as f:
                f.write("test")
            os.remove(test_file)
            return True
        except Exception as e:
            print(f"权限检查失败: {e}")
            return False
    
    @staticmethod
    def check_port_available(port):
        """检查端口是否可用"""
        try:
            sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            sock.bind(("localhost", port))
            sock.close()
            return True
        except:
            return False
    
    @staticmethod
    def find_available_port(start_port, max_attempts=10):
        """查找可用端口"""
        for i in range(max_attempts):
            port = start_port + i
            if CrossPlatformAdapter.check_port_available(port):
                return port
        return None

# 环境检查
def check_environment():
    """检查压测环境"""
    print("\n=== 压测环境检查 ===")
    
    # 1. 检查操作系统
    platform_name = CrossPlatformAdapter.get_platform()
    print(f"1. 操作系统: {platform_name}")
    
    # 2. 检查权限
    print(f"2. 权限检查: {'通过' if CrossPlatformAdapter.check_permissions() else '失败'}")
    
    # 3. 检查 locust 安装
    try:
        import locust
        print(f"3. Locust 安装: 通过 (版本: {locust.__version__})")
    except ImportError:
        print("3. Locust 安装: 失败，请运行 pip install locust")
        return False
    
    # 4. 检查服务可达性
    print("4. 服务可达性检查...")
    try:
        import requests
        response = requests.get("http://localhost:8000", timeout=5)
        print(f"   服务状态: 运行中 (状态码: {response.status_code})")
    except Exception as e:
        print(f"   服务状态: 未运行或不可达 - {e}")
        print("   提示: 请先启动 FastAPI 服务")
        return False
    
    # 5. 检查端口占用
    print("5. 端口占用检查...")
    if not CrossPlatformAdapter.check_port_available(8089):
        # Locust 默认端口被占用，查找可用端口
        new_port = CrossPlatformAdapter.find_available_port(8089)
        if new_port:
            print(f"   Locust 默认端口 8089 被占用，建议使用端口: {new_port}")
            print(f"   请运行命令: locust -f locustfile.py --host=http://localhost:8000 --web-port={new_port}")
        else:
            print("   未找到可用端口，请检查系统端口占用情况")
    else:
        print("   Locust 默认端口 8089: 可用")
    
    print("====================\n")
    return True

class LoginUser(HttpUser):
    wait_time = between(1, 3)  # 每个用户操作间隔 1-3 秒
    
    @task
    def login(self):
        """测试登录接口"""
        # 测试 JSON 格式的登录请求
        payload = {
            "username": "testuser",
            "password": "testpassword"
        }
        headers = {
            "Content-Type": "application/json"
        }
        
        # 发送请求并记录时间
        start_time = time.time()
        response = self.client.post("/api/v1/auth/login", json=payload, headers=headers)
        end_time = time.time()
        
        # 验证响应
        if response.status_code == 200:
            try:
                data = response.json()
                if "access_token" in data and "token_type" in data:
                    # 登录成功
                    pass
                else:
                    print(f"Login failed: Invalid response format - {data}")
            except json.JSONDecodeError:
                print(f"Login failed: Invalid JSON response - {response.text}")
        else:
            print(f"Login failed: Status code {response.status_code} - {response.text}")

    @task
    def login_form(self):
        """测试表单格式的登录请求"""
        # 测试表单格式的登录请求
        payload = {
            "username": "testuser",
            "password": "testpassword"
        }
        
        # 发送请求
        response = self.client.post("/api/v1/auth/login/form", data=payload)
        
        # 验证响应
        if response.status_code == 200:
            try:
                data = response.json()
                if "access_token" in data and "token_type" in data:
                    # 登录成功
                    pass
                else:
                    print(f"Form login failed: Invalid response format - {data}")
            except json.JSONDecodeError:
                print(f"Form login failed: Invalid JSON response - {response.text}")
        else:
            print(f"Form login failed: Status code {response.status_code} - {response.text}")

# 压测结果判定标准
@events.test_stop.add_listener
def on_test_stop(environment, **kwargs):
    """测试结束时打印结果判定"""
    print("\n=== 压测结果判定 ===")
    print(f"测试时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"总请求数: {environment.stats.total.num_requests}")
    print(f"失败请求数: {environment.stats.total.num_failures}")
    print(f"错误率: {environment.stats.total.fail_ratio:.2%}")
    print(f"平均响应时间: {environment.stats.total.avg_response_time:.2f} ms")
    print(f"95% 响应时间: {environment.stats.total.get_response_time_percentile(95):.2f} ms")
    print(f"99% 响应时间: {environment.stats.total.get_response_time_percentile(99):.2f} ms")
    print(f"最大响应时间: {environment.stats.total.max_response_time:.2f} ms")
    print(f"QPS: {environment.stats.total.total_rps:.2f}")
    
    # 判定标准
    print("\n=== 判定标准 ===")
    print("1. 错误率: 应低于 1%")
    print("2. 平均响应时间: 应低于 200 ms")
    print("3. 95% 响应时间: 应低于 500 ms")
    print("4. 无数据库连接池耗尽错误")
    
    # 判定结果
    error_rate_pass = environment.stats.total.fail_ratio < 0.01
    avg_response_time_pass = environment.stats.total.avg_response_time < 200
    p95_response_time_pass = environment.stats.total.get_response_time_percentile(95) < 500
    
    print("\n=== 判定结果 ===")
    print(f"错误率: {'通过' if error_rate_pass else '失败'}")
    print(f"平均响应时间: {'通过' if avg_response_time_pass else '失败'}")
    print(f"95% 响应时间: {'通过' if p95_response_time_pass else '失败'}")
    
    if error_rate_pass and avg_response_time_pass and p95_response_time_pass:
        print("\n🎉 压测结果: 全部通过！")
    else:
        print("\n❌ 压测结果: 部分失败，请检查服务性能")

if __name__ == "__main__":
    print("Locust 压测脚本")
    print("====================")
    
    # 执行环境检查
    if not check_environment():
        print("\n❌ 环境检查失败，无法执行压测")
        sys.exit(1)
    
    print("\n使用方法:")
    print("1. 启动 FastAPI 服务")
    print("2. 运行命令: locust -f locustfile.py --host=http://localhost:8000")
    print("3. 在浏览器中打开 http://localhost:8089 开始压测")
    print("\n建议压测配置:")
    print("- 并发用户数: 100-200")
    print("- 每秒新增用户数: 10-20")
    print("- 压测时间: 5-10 分钟")
    print("\n压测结束后会自动输出判定结果")
