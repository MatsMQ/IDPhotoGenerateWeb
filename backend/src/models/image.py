from tortoise.models import Model
from tortoise import fields
from enum import Enum


class ImageStatus(str, Enum):
    """图像处理状态枚举"""
    PENDING = "pending"
    PROCESSING = "processing"
    COMPLETED = "completed"
    FAILED = "failed"


class Image(Model):
    """图像模型"""
    id = fields.IntField(pk=True)
    original_filename = fields.CharField(max_length=255, description="原始文件名")
    stored_filename = fields.CharField(max_length=255, unique=True, description="存储文件名")
    file_path = fields.CharField(max_length=500, description="文件存储路径")
    file_size = fields.BigIntField(description="文件大小（字节）")
    file_format = fields.CharField(max_length=20, description="文件格式（jpg, png等）")
    file_hash = fields.CharField(max_length=64, description="文件MD5哈希值")
    mime_type = fields.CharField(max_length=100, description="MIME类型")
    width = fields.IntField(null=True, description="图像宽度")
    height = fields.IntField(null=True, description="图像高度")
    status = fields.CharEnumField(ImageStatus, default=ImageStatus.PENDING, description="处理状态")
    
    # 处理后图片的字段
    processed_filename = fields.CharField(max_length=255, null=True, description="处理后的文件名")
    processed_file_path = fields.CharField(max_length=500, null=True, description="处理后的文件路径")
    processed_file_size = fields.BigIntField(null=True, description="处理后的文件大小")
    processed_width = fields.IntField(null=True, description="处理后的图像宽度")
    processed_height = fields.IntField(null=True, description="处理后的图像高度")

    user = fields.ForeignKeyField("models.User", related_name="images", description="上传用户")
    created_at = fields.DatetimeField(auto_now_add=True, description="创建时间")
    updated_at = fields.DatetimeField(auto_now=True, description="更新时间")
    
    class Meta:
        table = "images"
        ordering = ["-created_at"]