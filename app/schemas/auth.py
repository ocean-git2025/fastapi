from pydantic import BaseModel, Field, field_validator
import re

class LoginRequest(BaseModel):
    username: str = Field(
        ..., 
        description="用户名",
        examples=["testuser", "测试用户"]
    )
    password: str = Field(
        ..., 
        description="密码",
        examples=["testpassword"]
    )
    
    @field_validator('username')
    @classmethod
    def validate_username(cls, v: str) -> str:
        """验证用户名"""
        # 1. 全空格过滤
        v = v.strip()
        if not v:
            raise ValueError('用户名不能为空')
        
        # 2. 计算用户名长度（中文字符按2个英文字符计算）
        def calculate_username_length(s: str) -> int:
            length = 0
            for char in s:
                if '\u4e00' <= char <= '\u9fff':  # 中文字符范围
                    length += 2
                else:
                    length += 1
            return length
        
        username_length = calculate_username_length(v)
        if username_length < 3:
            raise ValueError('用户名长度不能少于3个字符')
        if username_length > 20:
            raise ValueError('用户名长度不能超过20个字符')
        
        # 3. 特殊字符拦截（允许字母、数字、下划线和中文字符）
        if not re.match(r'^[a-zA-Z0-9_\u4e00-\u9fff]+$', v):
            raise ValueError('用户名只能包含字母、数字、下划线和中文字符')
        
        # 4. emoji 拦截
        # 使用更简单的方法检测 emoji 字符
        def contains_emoji(s: str) -> bool:
            for char in s:
                # 检查是否是 emoji 字符（简化版）
                if ord(char) > 0x1F000:
                    return True
            return False
        
        if contains_emoji(v):
            raise ValueError('用户名不能包含表情符号')
        
        return v
    
    @field_validator('password')
    @classmethod
    def validate_password(cls, v: str) -> str:
        """验证密码"""
        # 1. 全空格过滤
        v = v.strip()
        if not v:
            raise ValueError('密码不能为空')
        
        # 2. 长度校验
        if len(v) < 6:
            raise ValueError('密码长度不能少于6个字符')
        if len(v) > 32:
            raise ValueError('密码长度不能超过32个字符')
        
        # 3. 特殊字符拦截（允许字母、数字和常见特殊字符）
        if not re.match(r'^[a-zA-Z0-9_!@#$%^&*()]+$', v):
            raise ValueError('密码只能包含字母、数字和常见特殊字符')
        
        # 4. emoji 拦截
        # 使用更简单的方法检测 emoji 字符
        def contains_emoji(s: str) -> bool:
            for char in s:
                # 检查是否是 emoji 字符（简化版）
                if ord(char) > 0x1F000:
                    return True
            return False
        
        if contains_emoji(v):
            raise ValueError('密码不能包含表情符号')
        
        return v

class Token(BaseModel):
    access_token: str
    token_type: str

class TokenData(BaseModel):
    username: str | None = None