from tortoise.models import Model
from tortoise import fields
from enum import Enum


class ProcessType(str, Enum):
    """处理类型枚举"""
    RESIZE = "resize"
    CROP = "crop"
    ROTATE = "rotate"
    GRAYSCALE = "grayscale"
    BLUR = "blur"
    SHARPEN = "sharpen"
    BRIGHTNESS = "brightness"
    CONTRAST = "contrast"
    BATCH = "batch"
    IDPHOTO = "idphoto"


class ProcessHistory(Model):
    process_type = fields.CharEnumField(ProcessType, description="处理类型")
    process_params = fields.JSONField(description="处理参数（JSON格式）")
    result_path = fields.CharField(max_length=500, description="处理结果文件路径")
    result_size = fields.BigIntField(null=True, description="结果文件大小")
    processing_time = fields.FloatField(description="处理耗时（秒）")
    success = fields.BooleanField(description="是否成功")
    error_message = fields.TextField(null=True, description="错误信息")

    image = fields.ForeignKeyField("models.Image", related_name="process_histories", description="所属图像")
    user = fields.ForeignKeyField("models.User", related_name="process_histories", description="操作用户")
    created_at = fields.DatetimeField(auto_now_add=True, description="创建时间")

    class Meta:
        table = "process_histories"
        ordering = ["-created_at"]
