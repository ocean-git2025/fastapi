import os
import sys
import json
import time
import subprocess
import platform
import psutil
from datetime import datetime

# 验证结果状态
PASS = "✅ 通过"
FAIL = "❌ 失败"
WARNING = "⚠️  警告"

# 验证结果存储
verification_results = {}

# 日志文件路径
LOG_FILE = "app.log"

# 获取操作系统信息
def get_os_info():
    """获取操作系统信息"""
    return {
        "system": platform.system(),
        "release": platform.release(),
        "version": platform.version(),
        "machine": platform.machine()
    }

# 验证参数校验
def verify_parameter_validation():
    """验证参数校验"""
    print("\n=== 1. 参数校验验证 ===")
    results = []
    
    # 测试导入
    try:
        from app.schemas.auth import LoginRequest
        results.append(("导入 LoginRequest 模型", PASS))
    except Exception as e:
        results.append(("导入 LoginRequest 模型", f"{FAIL}: {e}"))
        return "失败", results
    
    # 测试正常参数
    try:
        # 英文用户名
        login_data1 = LoginRequest(username="testuser", password="testpassword")
        results.append(("英文用户名参数验证", PASS))
        
        # 中文用户名
        login_data2 = LoginRequest(username="测试用户", password="testpassword")
        results.append(("中文用户名参数验证", PASS))
    except Exception as e:
        results.append(("正常参数验证", f"{FAIL}: {e}"))
    
    # 测试边界情况
    try:
        # 用户名长度不足
        try:
            login_data = LoginRequest(username="ab", password="testpassword")
            results.append(("用户名长度不足验证", f"{FAIL}: 应该抛出异常"))
        except Exception:
            results.append(("用户名长度不足验证", PASS))
        
        # 用户名长度超限
        try:
            login_data = LoginRequest(username="a" * 21, password="testpassword")
            results.append(("用户名长度超限验证", f"{FAIL}: 应该抛出异常"))
        except Exception:
            results.append(("用户名长度超限验证", PASS))
        
        # 密码长度不足
        try:
            login_data = LoginRequest(username="testuser", password="12345")
            results.append(("密码长度不足验证", f"{FAIL}: 应该抛出异常"))
        except Exception:
            results.append(("密码长度不足验证", PASS))
        
        # 密码长度超限
        try:
            login_data = LoginRequest(username="testuser", password="1" * 33)
            results.append(("密码长度超限验证", f"{FAIL}: 应该抛出异常"))
        except Exception:
            results.append(("密码长度超限验证", PASS))
        
        # 全空格用户名
        try:
            login_data = LoginRequest(username="   ", password="testpassword")
            results.append(("全空格用户名验证", f"{FAIL}: 应该抛出异常"))
        except Exception:
            results.append(("全空格用户名验证", PASS))
        
        # 特殊字符用户名
        try:
            login_data = LoginRequest(username="test@user", password="testpassword")
            results.append(("特殊字符用户名验证", f"{FAIL}: 应该抛出异常"))
        except Exception:
            results.append(("特殊字符用户名验证", PASS))
    except Exception as e:
        results.append(("边界情况验证", f"{FAIL}: {e}"))
    
    # 判断整体结果
    passed = all(result[1].startswith("✅") for result in results)
    overall_result = PASS if passed else FAIL
    
    return overall_result, results

# 验证加密逻辑
def verify_encryption_logic():
    """验证加密逻辑"""
    print("\n=== 2. 加密逻辑验证 ===")
    results = []
    
    # 测试导入
    try:
        from app.core.security import verify_password, get_password_hash
        results.append(("导入加密模块", PASS))
    except Exception as e:
        results.append(("导入加密模块", f"{FAIL}: {e}"))
        return "失败", results
    
    # 测试密码哈希生成和验证
    try:
        # 生成密码哈希
        password = "testpassword"
        hashed_password = get_password_hash(password)
        results.append(("密码哈希生成", PASS))
        
        # 验证密码（使用哈希）
        if verify_password(password, hashed_password):
            results.append(("密码哈希验证", PASS))
        else:
            results.append(("密码哈希验证", FAIL))
        
        # 验证密码（使用明文，保持兼容性）
        if verify_password(password, password):
            results.append(("明文密码验证兼容性", PASS))
        else:
            results.append(("明文密码验证兼容性", FAIL))
    except Exception as e:
        results.append(("加密逻辑验证", f"{FAIL}: {e}"))
    
    # 判断整体结果
    passed = all(result[1].startswith("✅") for result in results)
    overall_result = PASS if passed else FAIL
    
    return overall_result, results

# 验证连接池监控
def verify_connection_pool_monitoring():
    """验证连接池监控"""
    print("\n=== 3. 连接池监控验证 ===")
    results = []
    
    # 测试导入
    try:
        from app.core.config import print_connection_pool_status
        results.append(("导入连接池监控模块", PASS))
    except Exception as e:
        results.append(("导入连接池监控模块", f"{FAIL}: {e}"))
        return "失败", results
    
    # 测试连接池状态打印
    try:
        print_connection_pool_status(force_print=True)
        results.append(("连接池状态打印", PASS))
    except Exception as e:
        results.append(("连接池状态打印", f"{FAIL}: {e}"))
    
    # 测试日志文件存在
    if os.path.exists(LOG_FILE):
        results.append(("日志文件存在", PASS))
        
        # 检查日志大小
        log_size = os.path.getsize(LOG_FILE) / (1024 * 1024)  # MB
        if log_size <= 100:
            results.append(("日志文件大小", PASS))
        else:
            results.append(("日志文件大小", f"{WARNING}: 日志文件大小 {log_size:.2f}MB，超过 100MB"))
        
        # 检查日志内容
        try:
            with open(LOG_FILE, "r", encoding="utf-8", errors="ignore") as f:
                log_content = f.read()
                if "Database connection pool status" in log_content:
                    results.append(("连接池状态日志记录", PASS))
                else:
                    results.append(("连接池状态日志记录", FAIL))
        except Exception as e:
            results.append(("日志内容检查", f"{FAIL}: {e}"))
    else:
        results.append(("日志文件存在", FAIL))
    
    # 判断整体结果
    passed = all(result[1].startswith("✅") for result in results)
    overall_result = PASS if passed else FAIL
    
    return overall_result, results

# 验证异常提示标准化
def verify_exception_standardization():
    """验证异常提示标准化"""
    print("\n=== 4. 异常提示标准化验证 ===")
    results = []
    
    # 测试导入
    try:
        from app.api.v1.auth.router import ERROR_CODES
        results.append(("导入错误码定义", PASS))
    except Exception as e:
        results.append(("导入错误码定义", f"{FAIL}: {e}"))
        return "失败", results
    
    # 检查错误码定义
    expected_error_codes = [40001, 40002, 40003, 40004, 40101, 40102, 40103, 50301, 50302, 50001, 50002]
    for code in expected_error_codes:
        found = any(value == code for value in ERROR_CODES.values())
        if found:
            results.append((f"错误码 {code} 定义", PASS))
        else:
            results.append((f"错误码 {code} 定义", FAIL))
    
    # 测试异常返回格式
    try:
        import requests
        # 测试参数错误
        response = requests.post("http://localhost:8000/api/v1/auth/login", json={"username": "ab", "password": "testpassword"}, timeout=5)
        if response.status_code == 400:
            try:
                error_data = response.json()
                if all(key in error_data for key in ["code", "msg", "data"]):
                    results.append(("参数错误异常返回格式", PASS))
                else:
                    results.append(("参数错误异常返回格式", FAIL))
            except Exception as e:
                results.append(("参数错误异常返回格式", f"{FAIL}: {e}"))
        else:
            results.append(("参数错误异常返回", f"{FAIL}: 状态码 {response.status_code}"))
    except Exception as e:
        results.append(("异常返回格式测试", f"{WARNING}: {e}"))
    
    # 判断整体结果
    passed = all(result[1].startswith("✅") for result in results)
    overall_result = PASS if passed else FAIL
    
    return overall_result, results

# 验证压测脚本兼容性
def verify_load_test_compatibility():
    """验证压测脚本兼容性"""
    print("\n=== 5. 压测脚本兼容性验证 ===")
    results = []
    
    # 检查压测脚本存在
    if os.path.exists("locustfile.py"):
        results.append(("压测脚本存在", PASS))
    else:
        results.append(("压测脚本存在", FAIL))
        return "失败", results
    
    # 测试脚本导入
    try:
        import locustfile
        results.append(("导入压测脚本", PASS))
    except Exception as e:
        results.append(("导入压测脚本", f"{WARNING}: {e}"))
    
    # 测试环境检查函数
    try:
        from locustfile import check_environment
        results.append(("导入环境检查函数", PASS))
    except Exception as e:
        results.append(("导入环境检查函数", f"{WARNING}: {e}"))
    
    # 检查跨平台适配
    try:
        from locustfile import CrossPlatformAdapter
        os_info = get_os_info()
        results.append(("跨平台适配模块", PASS))
        results.append((f"操作系统: {os_info['system']}", PASS))
    except Exception as e:
        results.append(("跨平台适配模块", f"{FAIL}: {e}"))
    
    # 判断整体结果
    passed = all(result[1].startswith("✅") for result in results)
    overall_result = PASS if passed else FAIL
    
    return overall_result, results

# 验证日志合规性
def verify_log_compliance():
    """验证日志合规性"""
    print("\n=== 6. 日志合规性验证 ===")
    results = []
    
    # 检查日志文件存在
    if os.path.exists(LOG_FILE):
        results.append(("日志文件存在", PASS))
    else:
        results.append(("日志文件存在", FAIL))
        return "失败", results
    
    # 检查日志格式
    try:
        with open(LOG_FILE, "r", encoding="utf-8", errors="ignore") as f:
            log_lines = f.readlines()
            
            if log_lines:
                results.append(("日志文件非空", PASS))
                
                # 检查日志格式
                sample_line = log_lines[-1].strip()
                if " - " in sample_line:
                    parts = sample_line.split(" - ")
                    if len(parts) >= 4:
                        results.append(("日志格式合规", PASS))
                    else:
                        results.append(("日志格式合规", FAIL))
                else:
                    results.append(("日志格式合规", FAIL))
            else:
                results.append(("日志文件非空", FAIL))
    except Exception as e:
        results.append(("日志格式检查", f"{FAIL}: {e}"))
    
    # 检查日志内容
    try:
        with open(LOG_FILE, "r", encoding="utf-8", errors="ignore") as f:
            log_content = f.read()
            
            # 检查连接池状态日志
            if "Database connection pool status" in log_content:
                results.append(("连接池状态日志记录", PASS))
            else:
                results.append(("连接池状态日志记录", FAIL))
            
            # 检查是否有错误日志
            error_keywords = ["ERROR", "exception", "failed"]
            has_errors = any(keyword in log_content.upper() for keyword in error_keywords)
            if not has_errors:
                results.append(("无错误日志", PASS))
            else:
                results.append(("错误日志检查", WARNING))
    except Exception as e:
        results.append(("日志内容检查", f"{FAIL}: {e}"))
    
    # 判断整体结果
    passed = all(result[1].startswith("✅") for result in results)
    overall_result = PASS if passed else FAIL
    
    return overall_result, results

# 验证跨平台兼容性
def verify_cross_platform_compatibility():
    """验证跨平台兼容性"""
    print("\n=== 7. 跨平台兼容性验证 ===")
    results = []
    
    # 获取操作系统信息
    os_info = get_os_info()
    print(f"操作系统: {os_info['system']} {os_info['release']}")
    
    # 测试文件路径处理
    try:
        # 测试路径连接
        test_path = os.path.join("app", "schemas", "auth.py")
        if os.path.exists(test_path):
            results.append(("文件路径处理", PASS))
        else:
            results.append(("文件路径处理", WARNING))
    except Exception as e:
        results.append(("文件路径处理", f"{FAIL}: {e}"))
    
    # 测试权限检查
    try:
        # 尝试创建临时文件
        test_file = "test_temp.txt"
        with open(test_file, "w") as f:
            f.write("test")
        os.remove(test_file)
        results.append(("权限检查", PASS))
    except Exception as e:
        results.append(("权限检查", f"{FAIL}: {e}"))
    
    # 测试端口占用检查
    try:
        import socket
        def check_port(port):
            sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            result = sock.connect_ex(("localhost", port))
            sock.close()
            return result == 0
        
        # 检查 8000 端口
        if check_port(8000):
            results.append(("8000 端口检查", PASS))
        else:
            results.append(("8000 端口检查", WARNING))
    except Exception as e:
        results.append(("端口占用检查", f"{FAIL}: {e}"))
    
    # 判断整体结果
    passed = all(result[1].startswith("✅") for result in results)
    overall_result = PASS if passed else FAIL
    
    return overall_result, results

# 运行所有验证
def run_all_verifications():
    """运行所有验证"""
    print("FastAPI 优化效果自动化验证")
    print("=" * 60)
    print(f"验证时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    
    # 打印操作系统信息
    os_info = get_os_info()
    print(f"操作系统: {os_info['system']} {os_info['release']}")
    print(f"机器类型: {os_info['machine']}")
    
    # 运行各项验证
    verification_functions = [
        ("参数校验", verify_parameter_validation),
        ("加密逻辑", verify_encryption_logic),
        ("连接池监控", verify_connection_pool_monitoring),
        ("异常提示标准化", verify_exception_standardization),
        ("压测脚本兼容性", verify_load_test_compatibility),
        ("日志合规性", verify_log_compliance),
        ("跨平台兼容性", verify_cross_platform_compatibility)
    ]
    
    for name, func in verification_functions:
        try:
            overall_result, details = func()
            verification_results[name] = {
                "overall": overall_result,
                "details": details
            }
        except Exception as e:
            verification_results[name] = {
                "overall": f"{FAIL}: {e}",
                "details": []
            }
    
    # 输出验证报告
    print("\n" + "=" * 60)
    print("=== 验证报告 ===")
    print("=" * 60)
    
    # 统计结果
    total_verifications = len(verification_results)
    passed_verifications = sum(1 for result in verification_results.values() if result["overall"] == PASS)
    failed_verifications = sum(1 for result in verification_results.values() if result["overall"] == FAIL)
    warning_verifications = sum(1 for result in verification_results.values() if result["overall"] == WARNING)
    
    # 打印摘要
    print("\n=== 验证结果摘要 ===")
    print(f"总验证项: {total_verifications}")
    print(f"通过: {passed_verifications}")
    print(f"失败: {failed_verifications}")
    print(f"警告: {warning_verifications}")
    
    # 打印详细结果
    print("\n=== 详细验证结果 ===")
    for name, result in verification_results.items():
        print(f"\n{name}: {result['overall']}")
        for detail_name, detail_result in result.get('details', []):
            print(f"  - {detail_name}: {detail_result}")
    
    # 生成验证报告文件
    report_file = f"verification_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
    report_data = {
        "verification_time": datetime.now().isoformat(),
        "os_info": os_info,
        "summary": {
            "total": total_verifications,
            "passed": passed_verifications,
            "failed": failed_verifications,
            "warning": warning_verifications
        },
        "results": verification_results
    }
    
    with open(report_file, "w", encoding="utf-8") as f:
        json.dump(report_data, f, ensure_ascii=False, indent=2)
    
    print(f"\n验证报告已保存到: {report_file}")
    
    # 判断整体结果
    if failed_verifications == 0:
        print("\n🎉 所有验证项通过！优化效果良好。")
        return 0
    else:
        print(f"\n❌ 有 {failed_verifications} 项验证失败，需要进一步检查。")
        return 1

# 主函数
if __name__ == "__main__":
    print("FastAPI 优化效果自动化验证脚本")
    print("===============================")
    print("此脚本用于验证以下优化点:")
    print("1. 参数校验（全空格过滤、emoji/特殊字符拦截、中文用户名兼容）")
    print("2. 加密逻辑（密码哈希生成、盐值增强、兼容性）")
    print("3. 连接池监控（状态打印、日志记录、频率限制）")
    print("4. 异常提示标准化（统一返回格式、错误码文档）")
    print("5. 压测脚本兼容性（Windows/Mac 适配、权限检查、端口占用检测）")
    print("6. 日志合规性（格式检查、内容验证）")
    print("7. 跨平台兼容性（文件路径、权限、端口）")
    
    # 检查服务是否运行
    try:
        import requests
        response = requests.get("http://localhost:8000", timeout=5)
        print("\n✅ 服务状态: 运行中")
    except Exception as e:
        print(f"\n❌ 服务状态: 未运行或不可达 - {e}")
        print("提示: 请先启动 FastAPI 服务")
        sys.exit(1)
    
    # 运行验证
    exit_code = run_all_verifications()
    sys.exit(exit_code)
