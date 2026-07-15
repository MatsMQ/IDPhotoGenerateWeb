from models.user import User
from crud import user as user_crud
from api.deps import get_current_user, get_current_active_user, get_current_admin_user
from fastapi import APIRouter, Depends, HTTPException, status, Query
from schemas.user import UserCreate, UserResponse, UserUpdate, UserPasswordUpdate, UserAdminUpdate, MessageResponse, EmailCodeRequest
from typing import List
from services.email_services import email_service
import random
import string
from datetime import datetime, timedelta

# 临时存储验证码（生产环境应该使用 Redis）
verification_codes = {}


router = APIRouter()


@router.post("/send-verification-code", response_model=MessageResponse)
async def send_email_verification_code(request: EmailCodeRequest):
    """发送邮箱验证码"""
    email = request.email
    
    # 检查邮箱是否已注册
    existing_user = await user_crud.get_user_by_email(email)
    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="该邮箱已被注册"
        )
    
    # 检查是否在1分钟内已经发送过验证码
    now = datetime.now()
    if email in verification_codes:
        last_sent_time, _, _ = verification_codes[email]
        if now - last_sent_time < timedelta(minutes=1):
            raise HTTPException(
                status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                detail="发送验证码太频繁，请1分钟后再试"
            )
    
    # 生成6位数字验证码
    code = ''.join(random.choices(string.digits, k=6))
    
    # 存储验证码，有效期5分钟
    verification_codes[email] = (now, code, now + timedelta(minutes=5))
    
    # 发送验证码邮件
    success = email_service.send_email_verification_code(email, code)
    
    if not success:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="发送验证码失败，请稍后重试"
        )
    
    return MessageResponse(message="验证码已发送，请查收邮件")


@router.post("/", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
async def create_user(user: UserCreate):
    """创建新用户"""
    # 检查邮箱是否已存在
    existing_user = await user_crud.get_user_by_email(user.email)
    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="该邮箱已被注册"
        )
    
    # 验证验证码
    if user.code:
        now = datetime.now()
        if user.email not in verification_codes:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="请先获取验证码"
            )
        
        stored_time, stored_code, expires_at = verification_codes[user.email]
        
        # 检查验证码是否过期
        if now > expires_at:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="验证码已过期，请重新获取"
            )
        
        # 检查验证码是否正确
        if stored_code != user.code:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="验证码错误"
            )
        
        # 验证成功，删除验证码
        del verification_codes[user.email]
    
    db_user = await user_crud.create_user(user=user)
    return db_user


@router.get("/me", response_model=UserResponse)
async def get_current_user_info(current_user: User = Depends(get_current_user)):
    """获取当前用户信息"""
    return current_user


@router.put("/me", response_model=UserResponse)
async def update_current_user(user_update: UserUpdate, current_user: User = Depends(get_current_active_user)):
    """更新当前用户信息"""
    updated_user = await user_crud.update_user(current_user.id, user_update)
    if not updated_user:
        raise HTTPException(status_code=404, detail="用户不存在")
    return updated_user


@router.put("/me/password", response_model=MessageResponse)
async def update_password(password_update: UserPasswordUpdate, current_user: User = Depends(get_current_active_user)):
    updated_user = await user_crud.update_user_password(current_user.id, password_update.password)
    if not updated_user:
        raise HTTPException(status_code=404, detail="用户不存在")
    return MessageResponse(message="密码更新成功")


@router.delete("/me", response_model=MessageResponse)
async def delete_current_user(current_user: User = Depends(get_current_active_user)):
    success = await user_crud.delete_user(current_user.id)
    if not success:
        raise HTTPException(status_code=404, detail="用户不存在")
    return MessageResponse(message="用户删除成功")


# ========== 管理员相关端点 ==========
@router.get("/", response_model=List[UserResponse])
async def get_all_users(
    skip: int = Query(0, ge=0, description="跳过记录数"),
    limit: int = Query(20, ge=1, le=100, description="每页记录数"),
    current_user: User = Depends(get_current_admin_user)
):
    """获取所有用户列表（仅管理员）"""
    users = await user_crud.get_all_users(skip=skip, limit=limit)
    return users


@router.get("/{user_id}", response_model=UserResponse)
async def get_user_by_id(
    user_id: int,
    current_user: User = Depends(get_current_admin_user)
):
    """获取指定用户信息（仅管理员）"""
    user = await user_crud.get_user_by_id(user_id)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="用户不存在"
        )
    return user


@router.put("/{user_id}/admin", response_model=UserResponse)
async def set_user_admin(
    user_id: int,
    admin_update: UserAdminUpdate,
    current_user: User = Depends(get_current_admin_user)
):
    """设置用户的管理员权限（仅管理员可调用）"""
    # 不能修改自己的管理员状态
    if user_id == current_user.id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="不能修改自己的管理员状态"
        )
    
    # 获取目标用户
    target_user = await user_crud.get_user_by_id(user_id)
    if not target_user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="用户不存在"
        )
    
    # 更新用户状态
    update_data = {}
    if admin_update.is_admin is not None:
        update_data['is_admin'] = admin_update.is_admin
    if admin_update.is_active is not None:
        update_data['is_active'] = admin_update.is_active
    
    if not update_data:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="没有提供要更新的字段"
        )
    
    # 分别处理不同的更新
    if 'is_admin' in update_data:
        await user_crud.update_user_admin_status(user_id, update_data['is_admin'])
    
    if 'is_active' in update_data:
        if update_data['is_active']:
            await user_crud.activate_user(user_id, current_user)
        else:
            await user_crud.deactivate_user(user_id, current_user)
    
    # 获取更新后的用户
    updated_user = await user_crud.get_user_by_id(user_id)
    return updated_user


@router.post("/{user_id}/activate", response_model=MessageResponse)
async def activate_user(
    user_id: int,
    current_user: User = Depends(get_current_admin_user)
):
    """激活用户账户（仅管理员）"""
    user = await user_crud.activate_user(user_id, current_user)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="用户不存在"
        )
    return MessageResponse(message="用户账户已激活")


@router.post("/{user_id}/deactivate", response_model=MessageResponse)
async def deactivate_user(
    user_id: int,
    current_user: User = Depends(get_current_admin_user)
):
    """禁用用户账户（仅管理员）"""
    # 不能禁用自己
    if user_id == current_user.id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="不能禁用自己的账户"
        )
    
    user = await user_crud.deactivate_user(user_id, current_user)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="用户不存在"
        )
    return MessageResponse(message="用户账户已禁用")