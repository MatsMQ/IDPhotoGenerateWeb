from pydantic import BaseModel, EmailStr, Field
from datetime import datetime
from typing import Optional
from models.image import ImageStatus


class ImageBase(BaseModel):
    original_filename: str = Field(..., description="原始文件名")
    file_format: str = Field(..., description="文件格式")
    file_size: int = Field(..., description="文件大小")
    mime_type: str = Field(..., description="MIME类型")


class ImageCreate(ImageBase):
    file_path: str = Field(..., description="文件存储路径")
    stored_filename: str = Field(..., description="存储文件名")
    file_hash: str = Field(..., description="文件哈希值")
    width: Optional[int] = Field(None, description="图像宽度")
    height: Optional[int] = Field(None, description="图像高度")
    user_id: int = Field(..., description="用户ID")


class ImageUpdate(BaseModel):
    status: Optional[ImageStatus] = Field(None, description="处理状态")
    width: Optional[int] = Field(None, description="图像宽度")
    height: Optional[int] = Field(None, description="图像高度")
    processed_filename: Optional[str] = Field(None, description="处理后的文件名")
    processed_file_path: Optional[str] = Field(None, description="处理后的文件路径")
    processed_file_size: Optional[int] = Field(None, description="处理后的文件大小")
    processed_width: Optional[int] = Field(None, description="处理后的图像宽度")
    processed_height: Optional[int] = Field(None, description="处理后的图像高度")


class ImageResponse(BaseModel):
    id: int
    original_filename: str
    stored_filename: str
    file_path: str
    file_size: int
    file_format: str
    file_hash: str
    mime_type: str
    width: Optional[int]
    height: Optional[int]
    status: ImageStatus
    user_id: int
    created_at: datetime
    updated_at: datetime

    processed_filename: Optional[str] = None
    processed_file_path: Optional[str] = None
    processed_file_size: Optional[int] = None
    processed_width: Optional[int] = None
    processed_height: Optional[int] = None

    class Config:
        from_attributes = True


class ImageListResponse(BaseModel):
    total: int
    images: list[ImageResponse]

class ImageUploadResponse(BaseModel):
    image: ImageResponse
    task_id: str
    message: str
