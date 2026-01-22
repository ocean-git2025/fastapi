from fastapi import APIRouter, Depends, HTTPException, status, Body, Request
from fastapi.responses import JSONResponse
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session
from app.core.security import verify_password, create_access_token
from app.schemas.auth import LoginRequest, Token
from app.dependencies.auth import get_db

# 错误码定义
ERROR_CODES = {
    # 参数错误（400xx）
    "PARAM_LENGTH_ERROR": 40001,
    "PARAM_FORMAT_ERROR": 40002,
    "PARAM_EMPTY_ERROR": 40003,
    "PARAM_SPECIAL_CHAR_ERROR": 40004,
    
    # 认证错误（401xx）
    "AUTH_FAILED": 40101,
    "TOKEN_EXPIRED": 40102,
    "TOKEN_INVALID": 40103,
    
    # 数据库错误（503xx）
    "DB_CONNECTION_FAILED": 50301,
    "DB_QUERY_FAILED": 50302,
    
    # 服务器错误（500xx）
    "SERVER_ERROR": 50001,
    "TOKEN_GENERATION_FAILED": 50002,
}

# 自定义异常处理
async def custom_http_exception_handler(request: Request, exc: HTTPException):
    """自定义 HTTP 异常处理器"""
    # 根据异常状态码和详情映射错误码
    error_code = ERROR_CODES.get("SERVER_ERROR")  # 默认错误码
    error_msg = exc.detail
    
    # 映射具体错误码
    if exc.status_code == status.HTTP_400_BAD_REQUEST:
        if "length" in error_msg.lower():
            error_code = ERROR_CODES.get("PARAM_LENGTH_ERROR")
        elif "format" in error_msg.lower():
            error_code = ERROR_CODES.get("PARAM_FORMAT_ERROR")
        elif "empty" in error_msg.lower():
            error_code = ERROR_CODES.get("PARAM_EMPTY_ERROR")
        elif "special" in error_msg.lower():
            error_code = ERROR_CODES.get("PARAM_SPECIAL_CHAR_ERROR")
        else:
            error_code = ERROR_CODES.get("PARAM_FORMAT_ERROR")
    elif exc.status_code == status.HTTP_401_UNAUTHORIZED:
        error_code = ERROR_CODES.get("AUTH_FAILED")
    elif exc.status_code == status.HTTP_503_SERVICE_UNAVAILABLE:
        if "database" in error_msg.lower():
            error_code = ERROR_CODES.get("DB_CONNECTION_FAILED")
    elif exc.status_code == status.HTTP_500_INTERNAL_SERVER_ERROR:
        if "token" in error_msg.lower():
            error_code = ERROR_CODES.get("TOKEN_GENERATION_FAILED")
    
    # 返回标准化的错误响应
    return JSONResponse(
        status_code=exc.status_code,
        content={
            "code": error_code,
            "msg": error_msg,
            "data": None
        }
    )

# 创建路由器并添加自定义异常处理器
router = APIRouter()
router.add_exception_handler(HTTPException, custom_http_exception_handler)

@router.post("/login", response_model=Token)
async def login(
    # 支持 JSON 格式的请求
    login_data: LoginRequest = Body(...),
    db: Session = Depends(get_db)
):
    try:
        # 模拟用户验证（实际项目中应该从数据库查询）
        # 这里添加数据库操作的异常处理
        try:
            user = {"username": "testuser", "password": "testpassword"}
            # 实际项目中这里应该是数据库查询
            # user = db.query(User).filter(User.username == login_data.username).first()
        except Exception as db_error:
            raise HTTPException(
                status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                detail="Database connection failed",
            )
        
        if not user or not verify_password(login_data.password, user["password"]):
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Incorrect username or password",
                headers={"WWW-Authenticate": "Bearer"},
            )
        
        # 添加 token 生成失败的异常处理
        try:
            access_token = create_access_token(data={"sub": user["username"]})
        except Exception as token_error:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Token generation failed",
            )
        
        return {"access_token": access_token, "token_type": "bearer"}
    except HTTPException:
        # 重新抛出 HTTPException，保持原有错误处理
        raise
    except Exception as e:
        # 捕获其他未预期的异常
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Internal server error",
        )

# 同时支持表单格式的请求（为了兼容 OAuth2 流程）
@router.post("/login/form", response_model=Token)
async def login_form(
    form_data: OAuth2PasswordRequestForm = Depends(),
    db: Session = Depends(get_db)
):
    try:
        # 模拟用户验证（实际项目中应该从数据库查询）
        # 这里添加数据库操作的异常处理
        try:
            user = {"username": "testuser", "password": "testpassword"}
            # 实际项目中这里应该是数据库查询
            # user = db.query(User).filter(User.username == form_data.username).first()
        except Exception as db_error:
            raise HTTPException(
                status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                detail="Database connection failed",
            )
        
        if not user or not verify_password(form_data.password, user["password"]):
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Incorrect username or password",
                headers={"WWW-Authenticate": "Bearer"},
            )
        
        # 添加 token 生成失败的异常处理
        try:
            access_token = create_access_token(data={"sub": user["username"]})
        except Exception as token_error:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Token generation failed",
            )
        
        return {"access_token": access_token, "token_type": "bearer"}
    except HTTPException:
        # 重新抛出 HTTPException，保持原有错误处理
        raise
    except Exception as e:
        # 捕获其他未预期的异常
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Internal server error",
        )