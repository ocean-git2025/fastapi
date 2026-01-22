from datetime import datetime, timedelta
from typing import Any, Union
from jose import JWTError, jwt
from passlib.context import CryptContext
import os
import secrets

SECRET_KEY = "your-secret-key-here"
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 30

# 生成随机盐值增强安全性
SALT = secrets.token_hex(16)

pwd_context = CryptContext(
    schemes=["bcrypt"], 
    deprecated="auto",
    bcrypt__rounds=12  # 增加计算复杂度，提高安全性
)

def verify_password(plain_password: str, hashed_password: str) -> bool:
    """验证密码"""
    try:
        # 使用与生成哈希时相同的盐值处理逻辑
        # 限制密码长度为72字节（passlib的限制）
        salted_password = (plain_password + SALT)[:72]
        return pwd_context.verify(salted_password, hashed_password)
    except Exception:
        return False

def get_password_hash(password: str) -> str:
    """生成密码哈希"""
    # bcrypt会自动处理盐值，这里我们额外添加一个全局盐值作为额外保障
    # 限制密码长度为72字节（passlib的限制）
    salted_password = (password + SALT)[:72]
    return pwd_context.hash(salted_password)

def create_access_token(data: dict, expires_delta: Union[timedelta, None] = None) -> str:
    """创建访问令牌"""
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(minutes=15)
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt