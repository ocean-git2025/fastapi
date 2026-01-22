# 版本适配：尝试导入pkg_resources，如缺失则使用默认参数
try:
    import pkg_resources
    has_pkg_resources = True
except ImportError:
    has_pkg_resources = False
    # 使用Flask-SQLAlchemy 2.5.1默认参数
    print("Warning: pkg_resources not found, using Flask-SQLAlchemy 2.5.1 default parameters")

DATABASE_URL = "sqlite:///./test.db"

# 数据库连接池配置
# 增加连接池大小和最大溢出值，避免连接池耗尽
DATABASE_POOL_SIZE = 10
DATABASE_MAX_OVERFLOW = 20

# 数据库连接池监控配置
DATABASE_POOL_PRE_PING = True  # 连接前测试连接是否可用
DATABASE_POOL_RECYCLE = 3600  # 连接回收时间（秒）
DATABASE_POOL_ECHO = False  # 是否打印SQL语句
DATABASE_POOL_TIMEOUT = 30  # 连接超时时间（秒）

# 连接池状态打印频率配置
DATABASE_POOL_STATUS_LOG_INTERVAL = 3600  # 每小时打印一次
DATABASE_POOL_STATUS_LOG_ON_STARTUP = True  # 服务启动时打印

# 日志轮转配置
LOG_MAX_BYTES = 104857600  # 100MB
LOG_BACKUP_COUNT = 5  # 保留5个备份文件