import logging
import sys
from datetime import datetime
from pydantic_settings import BaseSettings
from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker

# 尝试导入 pkg_resources，用于版本检测
try:
    import pkg_resources
    has_pkg_resources = True
except ImportError:
    has_pkg_resources = False
    logger.warning("pkg_resources module not found, using fallback configuration")

# 配置日志
import logging.handlers

# 创建日志轮转处理器（单日志文件≤100MB）
file_handler = logging.handlers.RotatingFileHandler(
    'app.log',
    maxBytes=100 * 1024 * 1024,  # 100MB
    backupCount=5,  # 最多保留5个备份文件
    encoding='utf-8'
)

# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.StreamHandler(),
        file_handler
    ]
)

logger = logging.getLogger(__name__)

class Settings(BaseSettings):
    APP_NAME: str = "FastAPI Enterprise"
    APP_DESCRIPTION: str = "Enterprise-level API service"
    APP_VERSION: str = "1.0.0"
    
    # 数据库配置
    DATABASE_URL: str = "sqlite:///./test.db"
    
    # JWT配置
    SECRET_KEY: str = "your-secret-key"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    
    class Config:
        env_file = ".env"

settings = Settings()

# 创建数据库引擎（优化连接池配置）
# 根据是否有 pkg_resources 模块决定使用什么配置
if has_pkg_resources:
    # 有 pkg_resources 模块，使用优化配置
    engine = create_engine(
        settings.DATABASE_URL,
        connect_args={"check_same_thread": False},  # SQLite 特定配置
        pool_size=10,  # 连接池大小
        max_overflow=20,  # 最大溢出连接数
        pool_recycle=3600,  # 连接回收时间（秒）
        pool_pre_ping=True,  # 连接前ping测试，确保连接有效
        pool_use_lifo=True  # 使用后进先出策略，减少连接创建开销
    )
    logger.info("Using optimized database connection pool configuration")
else:
    # 没有 pkg_resources 模块，使用 Flask-SQLAlchemy 2.5.1 默认参数
    engine = create_engine(
        settings.DATABASE_URL,
        connect_args={"check_same_thread": False},  # SQLite 特定配置
        pool_size=5,  # Flask-SQLAlchemy 2.5.1 默认值
        max_overflow=10,  # Flask-SQLAlchemy 2.5.1 默认值
        pool_recycle=28800,  # Flask-SQLAlchemy 2.5.1 默认值（8小时）
        pool_pre_ping=False,  # Flask-SQLAlchemy 2.5.1 默认值
        pool_use_lifo=False  # Flask-SQLAlchemy 2.5.1 默认值
    )
    logger.info("Using Flask-SQLAlchemy 2.5.1 default database connection pool configuration")

# 创建会话工厂
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base = declarative_base()

# 用于跟踪连接池状态打印的时间
_last_pool_status_print_time = 0


def print_connection_pool_status(force_print=False):
    """打印数据库连接池状态并记录日志
    
    Args:
        force_print: 是否强制打印，默认为 False
            - False: 只在服务启动和每小时打印一次
            - True: 强制打印，不考虑时间间隔
    """
    import time
    global _last_pool_status_print_time
    
    # 检查是否需要打印
    current_time = time.time()
    if not force_print:
        # 计算距离上次打印的时间（小时）
        hours_since_last_print = (current_time - _last_pool_status_print_time) / 3600
        # 如果不是第一次打印，且距离上次打印不到1小时，则跳过
        if _last_pool_status_print_time > 0 and hours_since_last_print < 1:
            return
    
    # 更新上次打印时间
    _last_pool_status_print_time = current_time
    
    try:
        # 尝试获取连接池状态
        pool = engine.pool
        status_info = {
            "pool_size": pool.size(),
            "max_overflow": pool._max_overflow,
            "pool_recycle": pool._recycle,
            "pool_pre_ping": pool._pre_ping,
            "pool_use_lifo": pool._use_lifo,
        }
        
        # 打印连接池状态
        print("\n=== 数据库连接池状态 ===")
        for key, value in status_info.items():
            print(f"{key}: {value}")
        print("=====================\n")
        
        # 记录连接池状态到日志
        logger.info(f"Database connection pool status: {status_info}")
    except Exception as e:
        # 如果获取失败（如 SQLite 不支持某些属性），打印基本信息
        print(f"\n=== 数据库连接池状态 ===")
        print(f"获取连接池状态时出错: {e}")
        print(f"数据库 URL: {settings.DATABASE_URL}")
        print("=====================\n")
        
        # 记录错误到日志
        logger.warning(f"Failed to get connection pool status: {e}")
        logger.info(f"Database URL: {settings.DATABASE_URL}")