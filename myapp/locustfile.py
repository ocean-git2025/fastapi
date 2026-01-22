from locust import HttpUser, task, between, TaskSet
import json
import os
import sys
import socket
import subprocess
import platform

# 跨平台路径适配
def get_platform_path(path):
    """获取跨平台兼容的路径"""
    if platform.system() == "Windows":
        return path.replace("/", "\\")
    else:
        return path.replace("\\", "/")

# 权限检查
def check_permissions():
    """检查运行权限"""
    try:
        # 尝试创建临时文件来检查写权限
        temp_file = get_platform_path("./temp_test.txt")
        with open(temp_file, "w") as f:
            f.write("test")
        os.remove(temp_file)
        return True
    except Exception as e:
        print(f"权限检查失败: {e}")
        return False

# 检查端口是否被占用
def is_port_in_use(port):
    """检查端口是否被占用"""
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        return s.connect_ex(("localhost", port)) == 0

# 自动寻找可用端口
def find_available_port(start_port=8000, max_attempts=10):
    """寻找可用端口"""
    for port in range(start_port, start_port + max_attempts):
        if not is_port_in_use(port):
            return port
    return None

# 检查服务可达性
def check_service_reachable(host):
    """检查服务是否可达"""
    try:
        import requests
        response = requests.get(f"{host}/", timeout=5)
        return response.status_code < 500
    except Exception as e:
        print(f"服务可达性检查失败: {e}")
        return False

# 检查locust安装
def check_locust_installed():
    """检查locust是否安装"""
    try:
        subprocess.run([sys.executable, "-m", "locust", "--version"], 
                      capture_output=True, check=True)
        return True
    except Exception as e:
        print(f"Locust安装检查失败: {e}")
        return False

# 环境检查
def run_environment_checks():
    """运行环境检查"""
    print("=== 压测环境检查 ===")
    
    # 检查locust安装
    if not check_locust_installed():
        print("错误: Locust未安装，请运行 'pip install locust' 安装")
        return False
    
    # 检查权限
    if not check_permissions():
        print("错误: 权限不足，请以管理员/root权限运行")
        return False
    
    # 检查服务可达性
    host = "http://localhost:8000"
    if not check_service_reachable(host):
        print(f"警告: 服务 {host} 不可达，尝试寻找其他端口...")
        # 尝试寻找可用端口
        available_port = find_available_port(8000)
        if available_port:
            host = f"http://localhost:{available_port}"
            print(f"尝试使用端口 {available_port}: {host}")
        else:
            print("错误: 未找到可用端口")
            return False
    
    print("=== 环境检查通过 ===")
    return True

# 运行环境检查
if __name__ == "__main__":
    run_environment_checks()

class UserBehavior(TaskSet):
    """用户行为类"""
    
    @task(1)
    def login(self):
        """测试登录接口"""
        login_data = {
            "username": "admin",
            "password": "admin123"  # 使用符合长度要求的密码
        }
        headers = {
            "Content-Type": "application/json"
        }
        self.client.post("/api/v1/auth/login", json=login_data, headers=headers)

class WebsiteUser(HttpUser):
    """网站用户类"""
    tasks = [UserBehavior]
    wait_time = between(1, 3)  # 用户等待时间（秒）
    host = "http://localhost:8000"  # 测试目标主机

# 压测结果判定标准
"""
核心指标判定标准：
1. 响应时间：
   - 95%响应时间 < 500ms：优秀
   - 95%响应时间 < 1000ms：良好
   - 95%响应时间 < 2000ms：可接受
   - 95%响应时间 > 2000ms：需要优化

2. 错误率：
   - 错误率 < 1%：优秀
   - 错误率 < 5%：良好
   - 错误率 < 10%：可接受
   - 错误率 > 10%：需要优化

3. 吞吐量：
   - 根据服务器配置和预期用户数评估

4. 连接池状态：
   - 压测过程中无"连接池耗尽"错误
   - 内存使用率稳定在合理范围
"""

# 运行命令示例
"""
Windows:
locust -f locustfile.py

Mac/Linux:
python -m locust -f locustfile.py

压测参数建议：
- 并发用户数：根据服务器配置调整，建议从100开始
- 每秒新增用户数：建议从10开始
- 压测时间：建议至少持续5分钟
"""

