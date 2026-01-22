from fastapi import APIRouter, Depends, HTTPException
from app.schemas.auth import LoginRequest, LoginResponse
from app.core.security import verify_password, create_access_token
from app.dependencies.auth import get_db

router = APIRouter()

@router.post("/login", response_model=LoginResponse)
async def login(
    login_data: LoginRequest,
    db=Depends(get_db)
):
    # 这里应该从数据库查询用户
    # 为了演示，我们假设用户存在且密码正确
    if login_data.username != "admin" or not verify_password(login_data.password, "admin"):
        raise HTTPException(status_code=401, detail="Incorrect username or password")
    
    access_token = create_access_token(data={"sub": login_data.username})
    return {"access_token": access_token, "token_type": "bearer"}