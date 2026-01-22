from pydantic import BaseModel, Field, field_validator
import re
import unicodedata

class LoginRequest(BaseModel):
    model_config = {
        "populate_by_name": True
    }
    username: str = Field(..., min_length=3, max_length=20, description="用户名长度3-20位")
    password: str = Field(..., min_length=6, max_length=32, description="密码长度6-32位")
    
    @field_validator('username')
    @classmethod
    def validate_username(cls, v: str) -> str:
        # 全空格过滤
        if v.strip() == '':
            raise ValueError('用户名不能为空或全空格')
        
        # emoji/特殊字符拦截
        def is_emoji(char):
            try:
                # 获取字符的Unicode类别
                char_info = unicodedata.name(char)
                return 'EMOJI' in char_info
            except ValueError:
                return False
        
        if any(is_emoji(char) for char in v):
            raise ValueError('用户名不能包含emoji表情')
        
        # 计算用户名长度（中文字符按2个英文字符计算）
        def get_username_length(s):
            length = 0
            for char in s:
                if '\u4e00' <= char <= '\u9fff':
                    length += 2
                else:
                    length += 1
            return length
        
        username_length = get_username_length(v)
        if username_length < 3:
            raise ValueError('用户名长度不能少于3位（中文字符按2位计算）')
        if username_length > 20:
            raise ValueError('用户名长度不能超过20位（中文字符按2位计算）')
        
        # 中文用户名兼容，允许中文、字母、数字和下划线
        if not re.match(r'^[a-zA-Z0-9_\u4e00-\u9fff]+$', v):
            raise ValueError('用户名只能包含中文、字母、数字和下划线')
        
        return v
    
    @field_validator('password')
    @classmethod
    def validate_password(cls, v: str) -> str:
        # 全空格过滤
        if v.strip() == '':
            raise ValueError('密码不能为空或全空格')
        
        # emoji/特殊字符拦截
        def is_emoji(char):
            try:
                # 获取字符的Unicode类别
                char_info = unicodedata.name(char)
                return 'EMOJI' in char_info
            except ValueError:
                return False
        
        if any(is_emoji(char) for char in v):
            raise ValueError('密码不能包含emoji表情')
        
        # 密码长度校验
        if len(v) < 6:
            raise ValueError('密码长度不能少于6位')
        if len(v) > 32:
            raise ValueError('密码长度不能超过32位')
        
        # 允许密码包含字母、数字和常用特殊字符
        if not re.match(r'^[a-zA-Z0-9!@#$%^&*()_+-=\[\]{};\':"\\|,.<>\/?]+$', v):
            raise ValueError('密码只能包含字母、数字和常用特殊字符')
        
        return v

class LoginResponse(BaseModel):
    access_token: str
    token_type: str