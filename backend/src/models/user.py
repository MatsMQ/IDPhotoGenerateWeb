from pydoc import describe
from tortoise.models import Model
from tortoise import fields
from datetime import datetime, timedelta
import secrets
import random, string


class User(Model):
    id = fields.IntField(pk=True)
    email = fields.CharField(unique=True, max_length=255)
    hashed_password = fields.CharField(max_length=255)
    is_admin = fields.BooleanField(default=False, description="是否为管理员")
    
    # 用户激活/禁用
    is_active = fields.BooleanField(default=True, description="账户是否激活")
    
    # 邮箱验证
    is_verified = fields.BooleanField(default=False, description="邮箱是否已验证")
    verification_token = fields.CharField(max_length=255, null=True, description="邮箱验证令牌")
    verification_token_expires = fields.DatetimeField(null=True, description="验证令牌过期时间")
    
    # 密码重置
    reset_password_token = fields.CharField(max_length=255, null=True, description="密码重置令牌")
    reset_password_token_expires = fields.DatetimeField(null=True, description="重置令牌过期时间")
    
    # 用户信息扩展
    username = fields.CharField(max_length=100, null=True, description="用户名")
    created_at = fields.DatetimeField(auto_now_add=True, description="创建时间")
    updated_at = fields.DatetimeField(auto_now=True, description="更新时间")
    last_login = fields.DatetimeField(null=True, description="最后登录时间")

    email_verification_code = fields.CharField(max_length=6, null=True, description="邮箱验证码")
    email_verification_code_expires = fields.DatetimeField(null=True, description="验证码过期时间")


    class Meta:
        table = "users"

    def generate_verification_token(self) -> str:
        """生成邮箱验证令牌"""
        token = secrets.token_urlsafe(32)
        self.verification_token = token
        self.verification_token_expires = datetime.utcnow() + timedelta(hours=24)
        return token
    
    def generate_reset_password_token(self) -> str:
        """生成密码重置令牌"""
        token = secrets.token_urlsafe(32)
        self.reset_password_token = token
        self.reset_password_token_expires = datetime.utcnow() + timedelta(hours=1)
        return token
    
    def clear_verification_token(self):
        """清除验证令牌"""
        self.verification_token = None
        self.verification_token_expires = None
    
    def clear_reset_password_token(self):
        """清除重置令牌"""
        self.reset_password_token = None
        self.reset_password_token_expires = None

    def generate_email_verification_code(self) -> str:
        """生成6位数字邮箱验证码"""
        code = ''.join(random.choices(string.digits, k=6))
        self.email_verification_code = code
        self.email_verification_code_expires = datetime.utcnow() + timedelta(hours=5)
        return code

    def clear_email_verification_code(self):
        """清除邮箱验证码"""
        self.email_verification_code = None
        self.email_verification_code_expires = None



