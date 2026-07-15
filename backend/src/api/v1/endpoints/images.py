import os
import hashlib
import aiofiles
from datetime import datetime
from fastapi import APIRouter, UploadFile, File, HTTPException, Depends, status, Query
from fastapi.responses import FileResponse
from PIL import Image as PILImage
from typing import Optional
from crud import image as image_crud
from crud import user as user_crud
from schemas.image import ImageCreate, ImageResponse, ImageListResponse, ImageUploadResponse
from models.image import ImageStatus
from api.deps import get_current_active_user
from models.user import User
from tasks.image_tasks import process_image, batch_process_images

router = APIRouter()

ALLOWED_EXTENSIONS = {"jpg", "jpeg", "png", "gif", "bmp", "webp", "tiff"}

ALLOWED_MIME_TYPES = {
    "image/jpeg",
    "image/png",
    "image/gif",
    "image/bmp",
    "image/webp",
    "image/tiff"
}
MAX_FILE_SIZE = 50 * 1024 * 1024

from core.config import upload_dir as UPLOAD_DIR, processed_dir


def get_file_extension(filename: str) -> str:
    """获取文件扩展名"""
    return filename.rsplit(".", 1)[1].lower() if "." in filename else ""


def generate_unique_filename(original_filename: str) -> str:
    """生成唯一的文件名"""
    ext = get_file_extension(original_filename)
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    random_str = hashlib.md5(f"{original_filename}{timestamp}".encode()).hexdigest()[:8]
    return f"{timestamp}_{random_str}.{ext}"


def calculate_file_hash(file_content: bytes) -> str:
    """计算文件的 MD5 哈希值"""
    return hashlib.md5(file_content).hexdigest()


def get_image_dimensions(file_path: str) -> tuple[Optional[int], Optional[int]]:
    """获取图像的宽度和高度"""
    try:
        with PILImage.open(file_path) as img:
            return img.size
    except Exception:
        return None, None


@router.post("/upload", response_model=ImageUploadResponse, status_code=status.HTTP_201_CREATED)
async def upload_image(
    file: UploadFile = File(...),
    user_id: int = Query(..., description="用户ID"),
    return_existing: bool = Query(False, description="如果文件已存在，是否直接返回现有记录")
):
    """上传图像文件"""
    file_ext = get_file_extension(file.filename)
    if file_ext not in ALLOWED_EXTENSIONS:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"不支持的文件格式。支持的格式: {', '.join(ALLOWED_EXTENSIONS)}"
        )

    # 验证 MIME 类型
    if file.content_type not in ALLOWED_MIME_TYPES:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"不支持的 MIME 类型: {file.content_type}"
        )

    # 读取文件内容
    file_content = await file.read()

    # 验证文件大小
    if len(file_content) > MAX_FILE_SIZE:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"文件大小超过限制（最大 {MAX_FILE_SIZE // (1024 * 1024)}MB）"
        )

    # 验证用户是否存在
    user = await user_crud.get_user_by_id(user_id)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"用户 ID {user_id} 不存在"
        )

    # 计算文件哈希
    file_hash = calculate_file_hash(file_content)

    # 检查当前用户是否已存在相同文件（去重）
    existing_image = await image_crud.get_image_by_hash_and_user(file_hash, user_id)
    if existing_image:
        if return_existing:
            # 如果文件已存在且 return_existing=True，直接返回现有记录
            return {
                "image": existing_image,
                "task_id": "",
                "message": "文件已存在，返回现有记录"
            }
        else:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="该文件已存在"
            )

    # 创建上传目录
    user_upload_dir = os.path.join(UPLOAD_DIR, f"user_{user_id}")
    os.makedirs(user_upload_dir, exist_ok=True)

    # 生成唯一文件名
    stored_filename = generate_unique_filename(file.filename)
    file_path = os.path.join(user_upload_dir, stored_filename)

    # 保存文件
    async with aiofiles.open(file_path, "wb") as f:
        await f.write(file_content)

    # 获取图像尺寸
    width, height = get_image_dimensions(file_path)

    # 创建数据库记录
    image_create = ImageCreate(
        original_filename=file.filename,
        stored_filename=stored_filename,
        file_path=file_path,
        file_size=len(file_content),
        file_format=file_ext,
        file_hash=file_hash,
        mime_type=file.content_type,
        width=width,
        height=height,
        user_id=user_id
    )

    db_image = await image_crud.create_image(image_create)
    
    # 发送任务到 Celery 队列进行异步处理
    task = process_image.delay(db_image.id)
    
    # 可选：返回任务ID以便跟踪处理状态
    return {
        "image": db_image,
        "task_id": task.id,
        "message": "图像已上传，正在后台处理中"
    }


@router.get("/{image_id}", response_model=ImageResponse)
async def get_image(image_id: int, current_user: User = Depends(get_current_active_user)):
    """获取图像信息"""
    # 先获取图片
    image = await image_crud.get_image_by_id(image_id)
    # 检查图片是否存在
    if not image:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="图像不存在"
        )
    # 验证图片所属用户
    if image.user_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="无权访问此图片"
        )
    # 返回图片信息
    return image


@router.get("/{image_id}/download")
async def download_image(image_id: int, current_user: User = Depends(get_current_active_user)):
    image = await image_crud.get_image_by_id(image_id)
    if not image:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="图像不存在"
        )
    # 验证图片所属用户
    if image.user_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="无权访问此图片"
        )
    # 检查文件是否存在
    if not os.path.exists(image.file_path):
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="文件不存在"
        )
        
    return FileResponse(
        image.file_path,
        media_type=image.mime_type,
        filename=image.original_filename
    )


@router.get("/{image_id}/download-processed")
async def download_processed_image(image_id: int, current_user: User = Depends(get_current_active_user)):
    """下载处理后的图片"""
    image = await image_crud.get_image_by_id(image_id)
    if not image:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="图像不存在"
        )
    # 验证图片所属用户
    if image.user_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="无权访问此图片"
        )
    # 检查处理后的文件是否存在
    if not image.processed_file_path or not os.path.exists(image.processed_file_path):
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="处理后的图片不存在"
        )
        
    return FileResponse(
        image.processed_file_path,
        media_type="image/png",
        filename=image.processed_filename
    )


@router.get("/user/{user_id}", response_model=ImageListResponse)
async def get_user_images(
        user_id: int,
        skip: int = Query(0, ge=0, description="跳过记录数"),
        limit: int = Query(20, ge=1, le=100, description="每页记录数"),
        current_user: User = Depends(get_current_active_user)
):
    """获取用户的所有图像"""
    # 验证只能获取自己的图片
    if user_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="无权访问其他用户的图片"
        )

    images = await image_crud.get_images_by_user(user_id, skip=skip, limit=limit)
    total = await image_crud.count_images_by_user(user_id)
    return ImageListResponse(total=total, images=images)


@router.post("/batch", response_model=dict)
async def batch_upload_images(
    files: list[UploadFile] = File(...),
    current_user: User = Depends(get_current_active_user)
):
    """批量上传图像并异步处理"""
    if len(files) > 10:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="一次最多上传10个文件"
        )
    
    image_ids = []
    skipped_files = []
    
    for file in files:
        # 验证文件类型和大小
        file_ext = get_file_extension(file.filename)
        if file_ext not in ALLOWED_EXTENSIONS:
            skipped_files.append({
                "filename": file.filename,
                "reason": f"不支持的文件类型: {file_ext}"
            })
            continue
        
        # 读取文件内容
        file_content = await file.read()
        if len(file_content) > MAX_FILE_SIZE:
            skipped_files.append({
                "filename": file.filename,
                "reason": "文件大小超过限制"
            })
            continue
        
        # 计算文件哈希
        file_hash = calculate_file_hash(file_content)
        
        # 检查当前用户是否已存在相同文件（去重）
        existing_image = await image_crud.get_image_by_hash_and_user(file_hash, current_user.id)
        if existing_image:
            skipped_files.append({
                "filename": file.filename,
                "reason": "文件已存在"
            })
            continue
        
        # 创建上传目录
        user_upload_dir = os.path.join(UPLOAD_DIR, f"user_{current_user.id}")
        os.makedirs(user_upload_dir, exist_ok=True)
        
        # 生成唯一文件名
        stored_filename = generate_unique_filename(file.filename)
        file_path = os.path.join(user_upload_dir, stored_filename)
        
        # 保存文件
        async with aiofiles.open(file_path, "wb") as f:
            await f.write(file_content)
        
        # 获取图像尺寸
        width, height = get_image_dimensions(file_path)
        
        # 创建数据库记录
        image_create = ImageCreate(
            original_filename=file.filename,
            stored_filename=stored_filename,
            file_path=file_path,
            file_size=len(file_content),
            file_format=file_ext,
            file_hash=file_hash,
            mime_type=file.content_type,
            width=width,
            height=height,
            user_id=current_user.id
        )
        
        db_image = await image_crud.create_image(image_create)
        image_ids.append(db_image.id)
    
    response = {
        "total_files": len(files),
        "uploaded_count": len(image_ids),
        "skipped_count": len(skipped_files),
        "skipped_files": skipped_files
    }
    
    # 发送批量处理任务到 Celery 队列
    if image_ids:
        task = batch_process_images.delay(image_ids)
        response["task_id"] = task.id
        response["message"] = f"成功上传 {len(image_ids)} 个文件，正在后台批量处理中"
    else:
        response["message"] = "没有新文件被上传"
    
    return response


@router.get("/task/{task_id}")
async def get_task_status(task_id: str):
    """获取任务处理状态"""
    from core.celery_config import celery_app
    
    task_result = celery_app.AsyncResult(task_id)
    
    return {
        "task_id": task_id,
        "status": task_result.status,
        "result": task_result.result if task_result.ready() else None
    }

@router.post("/{image_id}/upload-processed", response_model=ImageResponse)
async def upload_processed_image(
    image_id: int,
    file: UploadFile = File(...),
    current_user: User = Depends(get_current_active_user)
):
    """上传处理后的图片"""
    # 获取原图
    image = await image_crud.get_image_by_id(image_id)
    if not image:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="图像不存在"
        )
    # 验证图片所属用户
    if image.user_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="无权修改此图片"
        )

    # 验证文件类型
    file_ext = get_file_extension(file.filename)
    if file_ext not in ALLOWED_EXTENSIONS:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"不支持的文件格式。支持的格式: {', '.join(ALLOWED_EXTENSIONS)}"
        )

    # 读取文件内容
    file_content = await file.read()

    # 验证文件大小
    if len(file_content) > MAX_FILE_SIZE:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"文件大小超过限制（最大 {MAX_FILE_SIZE // (1024 * 1024)}MB）"
        )

    # 创建处理后图片的目录
    user_processed_dir = os.path.join(processed_dir, f"user_{current_user.id}")
    os.makedirs(user_processed_dir, exist_ok=True)

    # 生成带有 _processed 后缀的文件名
    name, ext = os.path.splitext(image.stored_filename)
    processed_filename = f"{name}_processed.png"
    processed_file_path = os.path.join(user_processed_dir, processed_filename)

    # 保存文件
    async with aiofiles.open(processed_file_path, "wb") as f:
        print("=\n" * 10)
        print("上传处理后的图片到服务器:")
        print(processed_file_path)
        print("=\n" * 10)
        await f.write(file_content)

    # 获取图像尺寸
    processed_width, processed_height = get_image_dimensions(processed_file_path)

    # 更新数据库记录
    from schemas.image import ImageUpdate
    image_update = ImageUpdate(
        status=ImageStatus.COMPLETED,
        processed_filename=file.filename,
        processed_file_path=processed_file_path,
        processed_file_size=len(file_content),
        processed_width=processed_width,
        processed_height=processed_height
    )

    updated_image = await image_crud.update_image(image_id, image_update)
    return updated_image




@router.delete("/{image_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_image(image_id: int, current_user: User = Depends(get_current_active_user)):
    """删除图像"""
    import asyncio
    
    image = await image_crud.get_image_by_id(image_id)
    if not image:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="图像不存在"
        )
    # 验证图片所属用户
    if image.user_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="无权删除此图片"
        )

    # 删除文件（使用异步方式，避免阻塞事件循环）
    def remove_file(file_path):
        if file_path and os.path.exists(file_path):
            try:
                os.remove(file_path)
                print(f"成功删除文件: {file_path}")
            except Exception as e:
                print(f"删除文件失败 {file_path}: {e}")
    
    # 构建可能的文件路径列表
    files_to_delete = []
    
    # 添加原始图片（uploads 文件夹）
    if image.file_path:
        files_to_delete.append(image.file_path)
    
    # 添加处理后的图片
    if image.processed_file_path:
        files_to_delete.append(image.processed_file_path)
    
    # 为了兼容旧数据，也尝试在 processed 文件夹中查找
    if image.stored_filename:
        name, ext = os.path.splitext(image.stored_filename)
        processed_filename = f"{name}_processed.png"
        user_processed_dir = os.path.join(processed_dir, f"user_{image.user_id}")
        processed_path = os.path.join(user_processed_dir, processed_filename)
        if processed_path not in files_to_delete:
            files_to_delete.append(processed_path)
    
    # 在后台线程中执行文件删除操作
    loop = asyncio.get_event_loop()
    for file_path in files_to_delete:
        await loop.run_in_executor(None, remove_file, file_path)

    # 删除数据库记录
    await image_crud.delete_image(image_id)
