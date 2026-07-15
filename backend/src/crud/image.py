from typing import Optional
from models.image import Image, ImageStatus
from schemas.image import ImageCreate, ImageUpdate


async def create_image(image: ImageCreate) -> Image:
    """创建图像记录"""
    db_image = await Image.create(
        original_filename=image.original_filename,
        stored_filename=image.stored_filename,
        file_path=image.file_path,
        file_size=image.file_size,
        file_format=image.file_format,
        file_hash=image.file_hash,
        mime_type=image.mime_type,
        width=image.width,
        height=image.height,
        user_id=image.user_id
    )
    return db_image


async def get_image_by_id(image_id: int) -> Optional[Image]:
    """根据ID获取图像"""
    return await Image.filter(id=image_id).first()


async def get_image_by_hash(file_hash: str) -> Optional[Image]:
    """根据哈希值获取图像（用于去重）"""
    return await Image.filter(file_hash=file_hash).first()


async def get_image_by_hash_and_user(file_hash: str, user_id: int) -> Optional[Image]:
    """根据哈希值和用户ID获取图像（用于用户级去重）"""
    return await Image.filter(file_hash=file_hash, user_id=user_id).first()


async def get_images_by_user(user_id: int, skip: int = 0, limit: int = 100) -> list[Image]:
    """获取用户的所有图像"""
    return await Image.filter(user_id=user_id).offset(skip).limit(limit).all()


async def update_image(image_id: int, image_update: ImageUpdate) -> Optional[Image]:
    """更新图像信息"""
    image = await Image.filter(id=image_id).first()
    if not image:
        return None

    update_data = image_update.model_dump(exclude_unset=True)
    await image.update_from_dict(update_data)
    await image.save()
    return image


async def delete_image(image_id: int) -> bool:
    """删除图像"""
    image = await Image.filter(id=image_id).first()
    if not image:
        return False
    await image.delete()
    return True


async def get_all_images(skip: int = 0, limit: int = 100) -> list[Image]:
    """获取所有图像（管理员用）"""
    return await Image.all().offset(skip).limit(limit).all()


async def count_images_by_user(user_id: int) -> int:
    """统计用户的图像数量"""
    return await Image.filter(user_id=user_id).count()

