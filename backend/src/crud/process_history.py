from typing import Optional
from models.process_history import ProcessHistory
from schemas.process_history import ProcessHistoryCreate


async def create_process_history(history: ProcessHistoryCreate) -> ProcessHistory:
    """创建处理历史记录"""
    db_history = await ProcessHistory.create(
        process_type=history.process_type,
        process_params=history.process_params,
        result_path=history.result_path,
        result_size=history.result_size,
        processing_time=history.processing_time,
        success=history.success,
        error_message=history.error_message,
        image_id=history.image_id,
        user_id=history.user_id
    )
    return db_history


async def get_history_by_id(history_id: int) -> Optional[ProcessHistory]:
    """根据ID获取处理历史"""
    return await ProcessHistory.filter(id=history_id).prefetch_related('image').first()


async def get_histories_by_image(image_id: int, skip: int = 0, limit: int = 100) -> list[ProcessHistory]:
    """获取图像的所有处理历史"""
    return await ProcessHistory.filter(image_id=image_id).prefetch_related('image').offset(skip).limit(limit).all()


async def get_histories_by_user(user_id: int, skip: int = 0, limit: int = 100) -> list[ProcessHistory]:
    """获取用户的所有处理历史"""
    return await ProcessHistory.filter(user_id=user_id).prefetch_related('image').offset(skip).limit(limit).all()


async def get_all_histories(skip: int = 0, limit: int = 100) -> list[ProcessHistory]:
    """获取所有处理历史（管理员用）"""
    return await ProcessHistory.all().prefetch_related('image').offset(skip).limit(limit).all()


async def count_histories_by_user(user_id: int) -> int:
    """统计用户的处理历史数量"""
    return await ProcessHistory.filter(user_id=user_id).count()


async def count_histories_by_image(image_id: int) -> int:
    """统计图像的处理历史数量"""
    return await ProcessHistory.filter(image_id=image_id).count()

async def count_all_histories() -> int:
    """统计所有处理历史数量（管理员用）"""
    return await ProcessHistory.all().count()







