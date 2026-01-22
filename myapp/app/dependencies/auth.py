from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from app.config import (
    DATABASE_URL, 
    DATABASE_POOL_SIZE, 
    DATABASE_MAX_OVERFLOW,
    DATABASE_POOL_PRE_PING,
    DATABASE_POOL_RECYCLE,
    DATABASE_POOL_ECHO,
    DATABASE_POOL_TIMEOUT,
    DATABASE_POOL_STATUS_LOG_INTERVAL,
    DATABASE_POOL_STATUS_LOG_ON_STARTUP,
    LOG_MAX_BYTES,
    LOG_BACKUP_COUNT
)
import logging
import time
from logging.handlers import RotatingFileHandler

# 配置日志轮转
logger = logging.getLogger(__name__)
if not logger.handlers:
    formatter = logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s')
    file_handler = RotatingFileHandler(
        'app.log',
        maxBytes=LOG_MAX_BYTES,
        backupCount=LOG_BACKUP_COUNT
    )
    file_handler.setFormatter(formatter)
    logger.addHandler(file_handler)
    logger.setLevel(logging.INFO)

# 连接池状态打印时间跟踪
last_pool_status_log_time = 0

# 服务启动时打印连接池状态
if DATABASE_POOL_STATUS_LOG_ON_STARTUP:
    def log_pool_status_on_startup():
        if hasattr(engine, 'pool'):
            pool = engine.pool
            logger.info(f"服务启动 - 数据库连接池初始状态: 活跃连接数={pool.checkedout()}, 空闲连接数={pool.checkedin()}, 大小={pool.size()}")
    
    # 延迟执行，确保engine已初始化
    import threading
    threading.Timer(1, log_pool_status_on_startup).start()

# 使用连接池配置
engine = create_engine(
    DATABASE_URL,
    pool_size=DATABASE_POOL_SIZE,
    max_overflow=DATABASE_MAX_OVERFLOW,
    pool_pre_ping=DATABASE_POOL_PRE_PING,
    pool_recycle=DATABASE_POOL_RECYCLE,
    echo=DATABASE_POOL_ECHO,
    pool_timeout=DATABASE_POOL_TIMEOUT
)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

def get_db():
    """获取数据库会话"""
    global last_pool_status_log_time
    db = SessionLocal()
    try:
        # 控制连接池状态打印频率
        current_time = time.time()
        if hasattr(engine, 'pool') and (current_time - last_pool_status_log_time >= DATABASE_POOL_STATUS_LOG_INTERVAL):
            pool = engine.pool
            logger.info(f"数据库连接池状态: 活跃连接数={pool.checkedout()}, 空闲连接数={pool.checkedin()}, 大小={pool.size()}")
            last_pool_status_log_time = current_time
        yield db
    except Exception as e:
        logger.error(f"数据库连接错误: {str(e)}")
        raise
    finally:
        try:
            db.close()
            # 只在打印频率允许时才打印关闭后的状态
            current_time = time.time()
            if hasattr(engine, 'pool') and (current_time - last_pool_status_log_time >= DATABASE_POOL_STATUS_LOG_INTERVAL):
                pool = engine.pool
                logger.info(f"数据库连接关闭后状态: 活跃连接数={pool.checkedout()}, 空闲连接数={pool.checkedin()}, 大小={pool.size()}")
                last_pool_status_log_time = current_time
        except Exception as e:
            logger.error(f"数据库连接关闭错误: {str(e)}")