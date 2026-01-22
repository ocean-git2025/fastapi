DATABASE_URL = "sqlite:///./test.db"

# 数据库连接池配置
# 故意设置较小的连接池大小来模拟连接池耗尽问题
DATABASE_POOL_SIZE = 1
DATABASE_MAX_OVERFLOW = 0