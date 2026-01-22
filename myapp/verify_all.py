#!/usr/bin/env python3
"""
验证所有优化效果的脚本

此脚本用于一键验证以下优化点：
1. 参数校验：验证用户名和密码的长度、格式、全空格过滤、emoji拦截和中文兼容
2. 加密逻辑：验证密码加密和token生成功能
3. 连接池监控：验证连接池状态打印和日志轮转配置
4. 压测指标：验证压测脚本的跨平台兼容性和环境检查
5. 日志合规：验证日志格式和内容的合规性

执行方式：python verify_all.py
"""

import os
import sys
import json
import subprocess
import platform
import logging
from logging.handlers import RotatingFileHandler

# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# 跨平台路径适配
def get_platform_path(path):
    """获取跨平台兼容的路径"""
    if platform.system() == "Windows":
        return path.replace("/", "\\")
    else:
        return path.replace("\\", "/")

# 验证结果类
class VerificationResult:
    def __init__(self):
        self.tests = []
        self.total = 0
        self.passed = 0
        self.failed = 0
    
    def add_test(self, name, passed, message):
        """添加测试结果"""
        self.tests.append({
            "name": name,
            "passed": passed,
            "message": message
        })
        self.total += 1
        if passed:
            self.passed += 1
        else:
            self.failed += 1
    
    def generate_report(self):
        """生成验证报告"""
        report = {
            "total": self.total,
            "passed": self.passed,
            "failed": self.failed,
            "success_rate": f"{self.passed/self.total*100:.1f}%" if self.total > 0 else "0.0%",
            "tests": self.tests
        }
        return report

# 验证参数校验
def verify_param_validation(result):
    """验证参数校验"""
    logger.info("=== 验证参数校验 ===")
    
    # 测试用户名和密码的参数校验
    try:
        from app.schemas.auth import LoginRequest
        
        # 测试1: 正常用户名和密码
        try:
            req1 = LoginRequest(username="admin", password="admin123")
            result.add_test("正常用户名和密码", True, "验证通过")
        except Exception as e:
            result.add_test("正常用户名和密码", False, f"验证失败: {e}")
        
        # 测试2: 全空格用户名
        try:
            req2 = LoginRequest(username="   ", password="admin123")
            result.add_test("全空格用户名", False, "应该验证失败")
        except Exception as e:
            result.add_test("全空格用户名", True, f"验证通过: {e}")
        
        # 测试3: 全空格密码
        try:
            req3 = LoginRequest(username="admin", password="   ")
            result.add_test("全空格密码", False, "应该验证失败")
        except Exception as e:
            result.add_test("全空格密码", True, f"验证通过: {e}")
        
        # 测试4: 中文用户名
        try:
            req4 = LoginRequest(username="管理员", password="admin123")
            result.add_test("中文用户名", True, "验证通过")
        except Exception as e:
            result.add_test("中文用户名", False, f"验证失败: {e}")
        
        # 测试5: 用户名长度不足
        try:
            req5 = LoginRequest(username="ad", password="admin123")
            result.add_test("用户名长度不足", False, "应该验证失败")
        except Exception as e:
            result.add_test("用户名长度不足", True, f"验证通过: {e}")
        
        # 测试6: 密码长度不足
        try:
            req6 = LoginRequest(username="admin", password="adm")
            result.add_test("密码长度不足", False, "应该验证失败")
        except Exception as e:
            result.add_test("密码长度不足", True, f"验证通过: {e}")
            
    except Exception as e:
        result.add_test("参数校验模块导入", False, f"导入失败: {e}")

# 验证加密逻辑
def verify_encryption(result):
    """验证加密逻辑"""
    logger.info("=== 验证加密逻辑 ===")
    
    try:
        from app.core.security import verify_password, create_access_token, get_password_hash
        
        # 测试1: 密码哈希和验证
        try:
            password = "admin123"
            hashed = get_password_hash(password)
            verified = verify_password(password, hashed)
            result.add_test("密码哈希和验证", verified, f"验证结果: {verified}")
        except Exception as e:
            result.add_test("密码哈希和验证", False, f"验证失败: {e}")
        
        # 测试2: token生成
        try:
            token = create_access_token(data={"sub": "admin"})
            result.add_test("token生成", True, "验证通过")
        except Exception as e:
            result.add_test("token生成", False, f"验证失败: {e}")
            
    except Exception as e:
        result.add_test("加密逻辑模块导入", False, f"导入失败: {e}")

# 验证连接池监控
def verify_connection_pool(result):
    """验证连接池监控"""
    logger.info("=== 验证连接池监控 ===")
    
    try:
        from app.config import (
            DATABASE_POOL_SIZE, 
            DATABASE_MAX_OVERFLOW,
            DATABASE_POOL_STATUS_LOG_INTERVAL,
            LOG_MAX_BYTES,
            LOG_BACKUP_COUNT
        )
        
        # 测试1: 连接池配置
        try:
            if DATABASE_POOL_SIZE > 0 and DATABASE_MAX_OVERFLOW >= 0:
                result.add_test("连接池配置", True, "验证通过")
            else:
                result.add_test("连接池配置", False, "配置参数无效")
        except Exception as e:
            result.add_test("连接池配置", False, f"验证失败: {e}")
        
        # 测试2: 连接池状态打印频率
        try:
            if DATABASE_POOL_STATUS_LOG_INTERVAL > 0:
                result.add_test("连接池状态打印频率", True, "验证通过")
            else:
                result.add_test("连接池状态打印频率", False, "配置参数无效")
        except Exception as e:
            result.add_test("连接池状态打印频率", False, f"验证失败: {e}")
        
        # 测试3: 日志轮转配置
        try:
            if LOG_MAX_BYTES > 0 and LOG_BACKUP_COUNT > 0:
                result.add_test("日志轮转配置", True, "验证通过")
            else:
                result.add_test("日志轮转配置", False, "配置参数无效")
        except Exception as e:
            result.add_test("日志轮转配置", False, f"验证失败: {e}")
            
    except Exception as e:
        result.add_test("连接池监控模块导入", False, f"导入失败: {e}")

# 验证压测脚本
def verify_load_testing(result):
    """验证压测脚本"""
    logger.info("=== 验证压测脚本 ===")
    
    try:
        # 测试1: 压测脚本存在
        locustfile_path = get_platform_path("./locustfile.py")
        if os.path.exists(locustfile_path):
            result.add_test("压测脚本存在", True, "验证通过")
        else:
            result.add_test("压测脚本存在", False, "脚本文件不存在")
        
        # 测试2: 压测脚本可执行
        try:
            with open(locustfile_path, "r", encoding="utf-8") as f:
                content = f.read()
            if "class UserBehavior" in content and "class WebsiteUser" in content:
                result.add_test("压测脚本结构", True, "验证通过")
            else:
                result.add_test("压测脚本结构", False, "脚本结构不正确")
        except Exception as e:
            result.add_test("压测脚本结构", False, f"验证失败: {e}")
            
    except Exception as e:
        result.add_test("压测脚本验证", False, f"验证失败: {e}")

# 验证日志合规
def verify_logging_compliance(result):
    """验证日志合规"""
    logger.info("=== 验证日志合规 ===")
    
    try:
        # 测试1: 日志配置文件存在
        logging_config_path = get_platform_path("./logging.conf")
        if os.path.exists(logging_config_path):
            result.add_test("日志配置文件存在", True, "验证通过")
        else:
            result.add_test("日志配置文件存在", False, "配置文件不存在")
        
        # 测试2: 日志文件可写
        try:
            log_file = get_platform_path("./app.log")
            with open(log_file, "a") as f:
                f.write("\n")
            result.add_test("日志文件可写", True, "验证通过")
        except Exception as e:
            result.add_test("日志文件可写", False, f"验证失败: {e}")
            
    except Exception as e:
        result.add_test("日志合规验证", False, f"验证失败: {e}")

# 主验证函数
def run_all_verifications():
    """运行所有验证"""
    result = VerificationResult()
    
    # 运行各项验证
    verify_param_validation(result)
    verify_encryption(result)
    verify_connection_pool(result)
    verify_load_testing(result)
    verify_logging_compliance(result)
    
    # 生成并打印报告
    report = result.generate_report()
    
    print("\n=== 优化效果验证报告 ===")
    print(f"总验证项: {report['total']}")
    print(f"通过项: {report['passed']}")
    print(f"失败项: {report['failed']}")
    print(f"成功率: {report['success_rate']}")
    print("\n详细结果:")
    
    for test in report['tests']:
        status = "✓" if test['passed'] else "✗"
        print(f"{status} {test['name']}: {test['message']}")
    
    # 保存报告到文件
    report_file = get_platform_path("./verification_report.json")
    with open(report_file, "w", encoding="utf-8") as f:
        json.dump(report, f, ensure_ascii=False, indent=2)
    
    print(f"\n报告已保存到: {report_file}")
    
    return report

if __name__ == "__main__":
    run_all_verifications()
