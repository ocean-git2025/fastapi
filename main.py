from fastapi import FastAPI
from app.api.v1.auth import router as auth_router
from app.core.config import settings, print_connection_pool_status

# 打印数据库连接池状态
print_connection_pool_status()

app = FastAPI(
    title=settings.APP_NAME,
    description=settings.APP_DESCRIPTION,
    version=settings.APP_VERSION
)

# 包含认证路由
app.include_router(
    auth_router,
    prefix="/api/v1/auth",
    tags=["authentication"]
)

@app.get("/")
async def root():
    return {"message": "Welcome to the API"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=True
    )