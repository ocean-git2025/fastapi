from fastapi import APIRouter, Depends, HTTPException, status, Request
from fastapi.responses import JSONResponse
from app.schemas.auth import LoginRequest, LoginResponse
from app.core.security import verify_password, create_access_token
from app.dependencies.auth import get_db
import logging
from sqlalchemy.exc import SQLAlchemyError

router = APIRouter()
logger = logging.getLogger(__name__)

# 错误码定义
ERROR_CODES = {
    # 参数错误
    "PARAM_LENGTH_ERROR": 40001,
    "PARAM_FORMAT_ERROR": 40002,
    "PARAM_EMPTY_ERROR": 40003,
    
    # 认证错误
    "AUTH_FAILED": 40101,
    "TOKEN_EXPIRED": 40102,
    "TOKEN_INVALID": 40103,
    
    # 数据库错误
    "DB_CONNECTION_ERROR": 50301,
    "DB_QUERY_ERROR": 50302,
    
    # 服务器错误
    "SERVER_ERROR": 50001,
    "TOKEN_GENERATION_ERROR": 50002,
}

# 自定义异常类
class CustomException(Exception):
    def __init__(self, code: int, msg: str):
        self.code = code
        self.msg = msg
        super().__init__(msg)

# 全局异常处理器
@router.exception_handler(CustomException)
async def custom_exception_handler(request: Request, exc: CustomException):
    return JSONResponse(
        status_code=status.HTTP_400_BAD_REQUEST if exc.code < 50000 else status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={"code": exc.code, "msg": exc.msg, "data": None}
    )

# HTTP异常处理器
@router.exception_handler(HTTPException)
async def http_exception_handler(request: Request, exc: HTTPException):
    # 映射HTTP状态码到自定义错误码
    code_mapping = {
        400: 40001,
        401: 40101,
        403: 40103,
        404: 40401,
        500: 50001,
    }
    code = code_mapping.get(exc.status_code, 50001)
    msg = exc.detail if isinstance(exc.detail, str) else "请求失败"
    return JSONResponse(
        status_code=exc.status_code,
        content={"code": code, "msg": msg, "data": None}
    )

# 通用异常处理器
@router.exception_handler(Exception)
async def general_exception_handler(request: Request, exc: Exception):
    logger.error(f"未捕获的异常: {exc}")
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={"code": 50001, "msg": "服务器内部错误", "data": None}
    )

# 错误码文档
"""
错误码说明：

40001: 参数长度错误 - 用户名或密码长度不符合要求
40002: 参数格式错误 - 用户名或密码格式不符合要求
40003: 参数为空错误 - 用户名或密码为空或全空格

40101: 认证失败 - 用户名或密码错误
40102: 令牌过期 - 访问令牌已过期
40103: 令牌无效 - 访问令牌格式错误或已被撤销

50301: 数据库连接失败 - 无法连接到数据库
50302: 数据库查询错误 - 数据库查询执行失败

50001: 服务器内部错误 - 服务器处理请求时发生错误
50002: 令牌生成失败 - 无法生成访问令牌
"""


@router.post("/login", response_model=LoginResponse)
async def login(
    login_data: LoginRequest,
    db=Depends(get_db)
):
    """用户登录接口"""
    try:
        # 这里应该从数据库查询用户
        # 为了演示，我们假设用户存在且密码正确
        if login_data.username != "admin" or login_data.password != "admin":
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="用户名或密码错误",
                headers={"WWW-Authenticate": "Bearer"},
            )
        
        try:
            access_token = create_access_token(data={"sub": login_data.username})
        except Exception as e:
            logger.error(f"Token生成失败: {str(e)}")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="生成访问令牌失败"
            )
        
        return {"access_token": access_token, "token_type": "bearer"}
    
    except SQLAlchemyError as e:
        logger.error(f"数据库连接失败: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="数据库连接错误"
        )
    
    except HTTPException:
        # 重新抛出HTTPException，保持原有错误处理
        raise
    
    except Exception as e:
        logger.error(f"登录接口内部错误: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="服务器内部错误"
        )