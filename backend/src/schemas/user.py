from pydantic import BaseModel, EmailStr, field_validator
from datetime import datetime


class UserCreate(BaseModel):
    email: EmailStr
    password: str
    username: str | None = None
    code: str | None = None

    @field_validator('password')
    @classmethod
    def validate_password(cls, v: str) -> str:
        if len(v) < 8:
            raise ValueError('密码至少需要8个字符')
        if not any(c.isupper() for c in v):
            raise ValueError('密码需要包含至少一个大写字母')
        if not any(c.islower() for c in v):
            raise ValueError('密码需要包含至少一个小写字母')
        if not any(c.isdigit() for c in v):
            raise ValueError('密码需要包含至少一个数字')
        return v


class UserUpdate(BaseModel):
    email: EmailStr | None = None
    username: str | None = None


class UserPasswordUpdate(BaseModel):
    password: str

    @field_validator('password')
    @classmethod
    def validate_password(cls, v: str) -> str:
        if len(v) < 8:
            raise ValueError('密码至少需要8个字符')
        if not any(c.isupper() for c in v):
            raise ValueError('密码需要包含至少一个大写字母')
        if not any(c.islower() for c in v):
            raise ValueError('密码需要包含至少一个小写字母')
        if not any(c.isdigit() for c in v):
            raise ValueError('密码需要包含至少一个数字')
        return v


class UserResponse(BaseModel):
    id: int
    email: EmailStr
    username: str | None = None
    is_admin: bool
    is_active: bool
    is_verified: bool
    created_at : datetime
    last_login: datetime | None

    class Config:
        from_attributes = True


class UserAdminUpdate(BaseModel):
    is_admin: bool | None = None
    is_active: bool | None = None

# ========== 邮箱验证相关 ==========
class EmailVerifyRequest(BaseModel):
    token: str


class EmailCodeRequest(BaseModel):
    email: EmailStr


class EmailVerifyResponse(BaseModel):
    message: str
    user: UserResponse


class ResendVerificationRequest(BaseModel):
    email: EmailStr


# ========== 密码重置相关 ==========
class PasswordResetRequest(BaseModel):
    email: EmailStr


class PasswordResetConfirm(BaseModel):
    token: str
    new_password: str
    
    @field_validator('new_password')
    @classmethod
    def validate_password(cls, v: str) -> str:
        if len(v) < 8:
            raise ValueError('密码至少需要8个字符')
        if not any(c.isupper() for c in v):
            raise ValueError('密码需要包含至少一个大写字母')
        if not any(c.islower() for c in v):
            raise ValueError('密码需要包含至少一个小写字母')
        if not any(c.isdigit() for c in v):
            raise ValueError('密码需要包含至少一个数字')
        return v


class PasswordResetResponse(BaseModel):
    message: str


# ========== 消息响应 ==========
class MessageResponse(BaseModel):
    message: str