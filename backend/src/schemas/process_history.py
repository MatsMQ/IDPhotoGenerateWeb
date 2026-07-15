from pydantic import BaseModel, Field, computed_field
from datetime import datetime
from typing import Optional, Any
from models.process_history import ProcessType


class ProcessHistoryBase(BaseModel):
    process_type: ProcessType = Field(..., description="处理类型")
    process_params: dict = Field(..., description="处理参数")


class ProcessHistoryCreate(ProcessHistoryBase):
    image_id: int = Field(..., description="图像ID")
    user_id: int = Field(..., description="用户ID")
    result_path: str = Field(..., description="结果文件路径")
    result_size: Optional[int] = Field(None, description="结果文件大小")
    processing_time: float = Field(..., description="处理耗时")
    success: bool = Field(..., description="是否成功")
    error_message: Optional[str] = Field(None, description="错误信息")


class ProcessHistoryResponse(BaseModel):
    id: int
    process_type: ProcessType
    process_params: dict
    result_path: str
    result_size: Optional[int]
    processing_time: float
    success: bool
    error_message: Optional[str]
    image_id: int
    user_id: int
    created_at: datetime
    image_name: Optional[str] = None

    class Config:
        from_attributes = True
        


class ProcessHistoryListResponse(BaseModel):
    total: int
    histories: list[ProcessHistoryResponse]


