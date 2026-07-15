import os
from datetime import datetime, timezone
from typing import List, Optional
from models.user import User
from crud import image as image_crud
from schemas.user import UserCreate, UserUpdate
from core.security import get_password_hash
from services.email_services import email_service


async def create_user(user: UserCreate) -> User:
    """创建用户并生成邮箱验证令牌"""
    hashed_password = get_password_hash(user.password)
    db_user = await User.create(
        email=user.email, 
        hashed_password=hashed_password,
        username = user.username,
    )

    verification_token = db_user.generate_verification_token()
    await db_user.save()

    email_service.send_verification_email(db_user.email, verification_token)

    return db_user


async def get_user_by_email(email: str) -> User | None:
    """根据邮箱获取用户"""
    return await User.filter(email=email).first()


async def get_user_by_id(user_id: int) -> User | None:
    """根据ID获取用户"""
    return await User.filter(id=user_id).first()

async def get_all_users(skip: int = 0, limit: int = 100) -> List[User]:
    """获取所有用户（管理员用）"""
    return await User.all().offset(skip).limit(limit).all()

async def count_all_users() -> int:
    """统计用户总数"""
    return await User.all().count()

async def update_user(user_id: int, user_update: UserUpdate) -> User | None:
    """更新用户信息"""
    user = await get_user_by_id(user_id)
    if not user:
        return None

    update_data = user_update.model_dump(exclude_unset=True)
    
    # 如果邮箱变更，需要重新验证
    if 'email' in update_data and update_data['email'] != user.email:
        update_data["is_verified"] = False
        user.generate_verification_token()
        email_service.send_verification_email(update_data['email'], user.verification_token)


    await user.update_from_dict(update_data)
    await user.save()
    return user


async def update_user_password(user_id: int, new_password: str) -> User | None: 
    """更新用户密码"""
    user = await get_user_by_id(user_id)
    if not user:
        return None

    hashed_password = get_password_hash(new_password)
    await user.update_from_dict({"hashed_password": hashed_password})
    await user.save()
    return user


async def delete_user(user_id: int) -> bool:
    """删除用户"""
    print("触发删除用户函数")
    user = await get_user_by_id(user_id)
    if not user:
        return False

    user_images = await image_crud.get_images_by_user(user_id)

    for img in user_images:
        try:
            if os.path.exists(img.file_path):
                print("正常触发删除图片")
                os.remove(img.file_path)
        except Exception as e:
            print(f"删除图片文件失败{e}")

    # 3. 删除用户的图片文件夹
    # 获取当前文件的绝对路径
    current_file = os.path.abspath(__file__)
    # 计算项目根目录的绝对路径
    project_root = os.path.dirname(os.path.dirname(os.path.dirname(current_file)))
    # 构建用户文件夹的绝对路径
    user_folder = os.path.join(project_root, "src", "uploads", f"user_{user_id}")
    print(f"用户文件夹路径: {user_folder}")
    print(f"用户ID: {user_id}")
    try:
        print("正在尝试删除文件")
        if os.path.exists(user_folder):
            print("正常触发删除文件夹")
            os.rmdir(user_folder)
        else:
            print("路径错误")
    except Exception as e:
        # 记录错误但继续执行
        print(f"删除用户文件夹失败: {e}")

    # 4. 删除用户记录
    await user.delete()
    return True

async def update_user_admin_status(user_id: int, is_admin: bool) -> User | None:
    """更新用户的管理员状态"""
    user = await get_user_by_id(user_id)
    if not user:
        return None
    
    await user.update_from_dict({"is_admin": is_admin})
    await user.save()
    return user


# ========== 邮箱验证相关 ==========
async def verify_email(token: str) -> Optional[User]:
    """验证邮箱"""
    user = await User.filter(verification_token=token).first()
    if not user:
        return None
    
    # 检查令牌是否过期
    if not user.verification_token_expires:
        return None
    if datetime.utcnow() > user.verification_token_expires.replace(tzinfo=None):
        return None
    
    # 验证成功
    user.is_verified = True
    user.clear_verification_token()
    await user.save()
    
    return user


async def resend_verification_email(email: str) -> bool:
    """重新发送验证邮件"""
    user = await get_user_by_email(email)
    if not user:
        return False
    
    if user.is_verified:
        return False
    
    # 生成新的验证令牌
    verification_token = user.generate_verification_token()
    await user.save()
    
    # 发送邮件
    return email_service.send_verification_email(email, verification_token)


# ========== 密码重置相关 ==========
async def request_password_reset(email: str) -> bool:
    """请求密码重置"""
    user = await get_user_by_email(email)
    if not user:
        # 即使找不到用户也返回成功（防止邮箱枚举）
        return True
    
    # 生成重置令牌
    reset_token = user.generate_reset_password_token()
    await user.save()
    
    # 发送邮件
    return email_service.send_password_reset_email(email, reset_token)


async def reset_password(token: str, new_password: str) -> Optional[User]:
    """重置密码"""
    user = await User.filter(reset_password_token=token).first()
    if not user:
        return None
    
    # 检查令牌是否过期
    if not user.reset_password_token_expires:
        return None
    if datetime.utcnow() > user.reset_password_token_expires.replace(tzinfo=None):
        return None
    
    # 更新密码
    hashed_password = get_password_hash(new_password)
    user.hashed_password = hashed_password
    user.clear_reset_password_token()
    await user.save()
    
    return user


# ========== 用户激活/禁用相关 ==========
async def activate_user(user_id: int, admin_user: User) -> Optional[User]:
    """激活用户（管理员操作）"""
    user = await get_user_by_id(user_id)
    if not user:
        return None
    
    if user.is_active:
        return user
    
    user.is_active = True
    await user.save()
    
    # 发送激活通知邮件
    email_service.send_account_activation_email(user.email, user.username)
    
    return user


async def deactivate_user(user_id: int, admin_user: User) -> Optional[User]:
    """禁用用户（管理员操作）"""
    user = await get_user_by_id(user_id)
    if not user:
        return None
    
    if not user.is_active:
        return user
    
    user.is_active = False
    await user.save()
    
    # 发送禁用通知邮件
    email_service.send_account_deactivation_email(user.email, user.username)
    
    return user


async def update_user_last_login(user_id: int) -> Optional[User]:
    """更新用户最后登录时间"""
    user = await get_user_by_id(user_id)
    if not user:
        return None
    
    user.last_login = datetime.utcnow()
    await user.save()
    return user