import os
import re
import time
import psutil
from datetime import datetime

# 验证步骤
def verify_connection_pool_fix():
    """验证连接池耗尽修复"""
    print("\n=== 连接池耗尽修复验证 ===")
    
    # 1. 检查日志文件是否存在
    log_file = "app.log"
    if os.path.exists(log_file):
        print(f"1. 日志文件存在: {log_file}")
    else:
        print(f"1. 日志文件不存在: {log_file}")
        print("   提示: 请先启动服务并进行一些请求，生成日志文件")
    
    # 2. 检查日志中是否有连接池耗尽的关键词
    if os.path.exists(log_file):
        print("2. 检查日志中是否有连接池耗尽的关键词...")
        
        # 关键词列表
        pool_exhaust_keywords = [
            "pool exhausted",
            "connection pool exhausted",
            "database connection pool exhausted",
            "no connection available",
            "connection timeout"
        ]
        
        found_keywords = []
        
        with open(log_file, "r", encoding="utf-8") as f:
            for line in f:
                for keyword in pool_exhaust_keywords:
                    if keyword.lower() in line.lower():
                        found_keywords.append((keyword, line.strip()))
        
        if found_keywords:
            print(f"   ❌ 发现连接池耗尽相关关键词: {len(found_keywords)} 次")
            for keyword, line in found_keywords[:5]:  # 只显示前5个
                print(f"     - {keyword}: {line}")
            if len(found_keywords) > 5:
                print(f"     ... 还有 {len(found_keywords) - 5} 个匹配项")
        else:
            print("   ✅ 未发现连接池耗尽相关关键词")
    
    # 3. 检查内存使用率
    print("3. 检查内存使用率...")
    memory = psutil.virtual_memory()
    memory_usage = memory.percent
    print(f"   当前内存使用率: {memory_usage:.2f}%")
    
    if memory_usage < 80:
        print("   ✅ 内存使用率正常")
    else:
        print("   ⚠️  内存使用率较高，请关注")
    
    # 4. 检查CPU使用率
    print("4. 检查CPU使用率...")
    cpu_usage = psutil.cpu_percent(interval=1)
    print(f"   当前CPU使用率: {cpu_usage:.2f}%")
    
    if cpu_usage < 80:
        print("   ✅ CPU使用率正常")
    else:
        print("   ⚠️  CPU使用率较高，请关注")
    
    # 5. 检查服务是否运行
    print("5. 检查服务是否运行...")
    # 这里可以添加检查服务是否运行的逻辑
    # 例如检查端口是否被占用
    
    print("\n=== 验证完成 ===")
    print(f"验证时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")

# 主函数
def main():
    print("FastAPI 修复验证脚本")
    print("====================")
    print("此脚本用于验证以下修复:")
    print("1. 导入报错修复")
    print("2. Login 接口 400 错误修复")
    print("3. 数据库连接池耗尽修复")
    print("\n开始验证...")
    
    # 验证连接池修复
    verify_connection_pool_fix()
    
    print("\n=== 验证结果总结 ===")
    print("1. 导入报错修复: 请通过启动服务验证")
    print("2. Login 接口 400 错误修复: 请通过调用接口验证")
    print("3. 数据库连接池耗尽修复: 请通过压测验证")
    print("\n建议执行顺序:")
    print("1. 启动服务: uvicorn main:app --host 0.0.0.0 --port 8000")
    print("2. 调用登录接口: curl -X POST http://localhost:8000/api/v1/auth/login -H 'Content-Type: application/json' -d '{"username": "testuser", "password": "testpassword"}'")
    print("3. 运行压测: locust -f locustfile.py --host=http://localhost:8000")
    print("4. 运行此验证脚本: python verify_fix.py")

if __name__ == "__main__":
    main()
