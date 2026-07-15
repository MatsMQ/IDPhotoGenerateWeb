from fastapi import APIRouter, HTTPException, status, Depends
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from jose import JWTError, jwt
from datetime import datetime, timedelta
from pydantic import BaseModel
from core.config import settings
from core.security import verify_password
from crud import user as user_crud
from api.deps import get_current_active_user
from schemas.user import (
    UserResponse,
    EmailVerifyRequest,
    EmailVerifyResponse,
    ResendVerificationRequest,
    PasswordResetRequest,
    PasswordResetConfirm,
    PasswordResetResponse,
    MessageResponse
)

router = APIRouter()

# JWT设置
SECRET_KEY = settings.SECRET_KEY
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 30

# 此处的tokenUrl是获取令牌的API
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/v1/auth/token")


# Token模型
class Token(BaseModel):
    access_token: str
    token_type: str


class TokenData(BaseModel):
    email: str | None = None


# 认证函数
async def authenticate_user(email: str, password: str):
    user = await user_crud.get_user_by_email(email)
    if not user:
        return False

     # 检查用户是否激活
    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="账户已被禁用，请联系管理员"
        )

    # 检查邮箱是否已验证
    if not user.is_verified:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="邮箱尚未验证，请先验证邮箱"
        )

    if not verify_password(password, user.hashed_password):
        return False
    return user


# 创建访问Token
def create_access_token(data: dict, expires_delta: timedelta | None = None):
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(minutes=15)
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt


# 登录端点
@router.post("/token", response_model=Token)
async def login_for_access_token(form_data: OAuth2PasswordRequestForm = Depends()):
    user = await authenticate_user(form_data.username, form_data.password)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="用户名或密码不正确",
            headers={"WWW-Authenticate": "Bearer"},
        )

    # 更新最后登录时间
    await user_crud.update_user_last_login(user.id)

    access_token_expires = timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = create_access_token(
        data={"sub": user.email}, expires_delta=access_token_expires
    )
    return {"access_token": access_token, "token_type": "bearer"}

# ========== 邮箱验证相关端点 ==========
@router.post("/verify-email", response_model=EmailVerifyResponse)
async def verify_email(request: EmailVerifyRequest):
    """验证邮箱"""
    user = await user_crud.verify_email(request.token)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="验证链接无效或已过期"
        )
    
    return EmailVerifyResponse(
        message="邮箱验证成功！",
        user=UserResponse.model_validate(user)
    )


@router.post("/resend-verification", response_model=MessageResponse)
async def resend_verification_email(request: ResendVerificationRequest):
    """重新发送验证邮件"""
    success = await user_crud.resend_verification_email(request.email)
    
    if not success:
        # 即使失败也返回成功消息（防止邮箱枚举）
        pass
    
    return MessageResponse(
        message="如果该邮箱已注册且未验证，验证邮件已重新发送，请查收"
    )


# ========== 密码重置相关端点 ==========
@router.post("/password-reset/request", response_model=MessageResponse)
async def request_password_reset(request: PasswordResetRequest):
    """请求密码重置"""
    await user_crud.request_password_reset(request.email)
    
    # 无论是否找到用户都返回相同消息（防止邮箱枚举）
    return MessageResponse(
        message="如果该邮箱已注册，密码重置链接已发送到您的邮箱"
    )

@router.get("/me", response_model=UserResponse)
async def get_current_user_info(current_user = Depends(get_current_active_user)):
    """获取当前登录用户信息，用于验证 token 是否有效"""
    return UserResponse.model_validate(current_user)

@router.post("/password-reset/confirm", response_model=PasswordResetResponse)
async def confirm_password_reset(request: PasswordResetConfirm):
    """确认密码重置"""
    user = await user_crud.reset_password(request.token, request.new_password)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="重置链接无效或已过期"
        )
    
    return PasswordResetResponse(
        message="密码重置成功，请使用新密码登录"
    )