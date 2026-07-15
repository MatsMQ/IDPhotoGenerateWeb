from multiprocessing import Process
from fastapi import APIRouter, Depends, HTTPException, status, Query
from typing import Optional

from starlette.routing import Router
from crud import process_history as history_crud
from schemas.process_history import ProcessHistoryResponse, ProcessHistoryListResponse, ProcessHistoryCreate
from api.deps import get_current_active_user
from models.user import User

router = APIRouter()

@router.post("/", response_model=ProcessHistoryResponse, status_code=status.HTTP_201_CREATED)
async def create_history(
    history: ProcessHistoryCreate,
    current_user: User = Depends(get_current_active_user)
):
    """创建处理历史记录"""
    # 验证只能为自己创建历史记录
    if history.user_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="无权为其他用户创建历史记录"
        )
    
    # 验证图像是否存在且属于当前用户
    from crud import image as image_crud
    image = await image_crud.get_image_by_id(history.image_id)
    if not image:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="图像不存在"
        )
    if image.user_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="无权为此图像创建历史记录"
        )
    
    db_history = await history_crud.create_process_history(history)
    # 手动设置 image_name
    response = ProcessHistoryResponse.model_validate(db_history)
    response.image_name = image.original_filename
    return response

@router.get("/user/{user_id}", response_model=ProcessHistoryListResponse)
async def get_user_history(
    user_id : int,
    skip : int = Query(0, ge=0, description="跳过的记录数"),
    limit : int = Query(20, ge=1, le=100, description="返回的记录数"),
    current_user : User = Depends(get_current_active_user)
):
    """获取用户的处理历史记录"""
    # 验证只能获取自己的历史记录
    if user_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="无权访问其他用户的历史记录"
        )
    
    histories = await history_crud.get_histories_by_user(user_id, skip=skip, limit=limit)
    total = await history_crud.count_histories_by_user(user_id)
    
    # 转换为响应模型并设置 image_name
    response_histories = []
    for h in histories:
        resp = ProcessHistoryResponse.model_validate(h)
        if hasattr(h, 'image') and h.image:
            resp.image_name = h.image.original_filename
        response_histories.append(resp)
    
    return ProcessHistoryListResponse(
        total=total,
        histories=response_histories
    )

@router.get("/image/{image_id}", response_model=ProcessHistoryListResponse)
async def get_image_history(
    image_id: int,
    skip: int = Query(0, ge=0, description="跳过记录数"),
    limit: int = Query(20, ge=1, le=100, description="每页记录数"),
    current_user: User = Depends(get_current_active_user)
):
    """获取图像的处理历史记录"""
    # 验证用户是否有权限查看该图像的历史记录
    # 这里需要先获取图像信息，检查所有权
    from crud import image as image_crud
    image = await image_crud.get_image_by_id(image_id)
    if not image:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="图像不存在"
        )
    if image.user_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="无权访问此图像的历史记录"
        )

    histories = await history_crud.get_histories_by_image(image_id, skip=skip, limit=limit)
    total = await history_crud.count_histories_by_image(image_id)
    
    # 转换为响应模型并设置 image_name
    response_histories = []
    for h in histories:
        resp = ProcessHistoryResponse.model_validate(h)
        resp.image_name = image.original_filename
        response_histories.append(resp)
    
    return ProcessHistoryListResponse(total=total, histories=response_histories)

@router.get("/{history_id}", response_model=ProcessHistoryResponse)
async def get_history_detail(
    history_id: int,
    current_user: User = Depends(get_current_active_user)
):
    """获取处理历史记录详情"""
    history = await history_crud.get_history_by_id(history_id)
    if not history:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="历史记录不存在"
        )
    # 验证用户是否有权限查看该历史记录
    if history.user_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="无权访问此历史记录"
        )
    
    # 转换为响应模型并设置 image_name
    response = ProcessHistoryResponse.model_validate(history)
    if hasattr(history, 'image') and history.image:
        response.image_name = history.image.original_filename
    return response

@router.get("/", response_model=ProcessHistoryListResponse)
async def get_all_histories(
    skip: int = Query(0, ge=0, description="跳过记录数"),
    limit: int = Query(20, ge=1, le=100, description="每页记录数"),
    current_user: User = Depends(get_current_active_user)
):
    """获取所有处理历史记录（仅管理员）"""
    # 检查用户是否为管理员
    if not getattr(current_user, 'is_admin', False):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="只有管理员可以查看所有历史记录"
        )

    histories = await history_crud.get_all_histories(skip=skip, limit=limit)
    total = await history_crud.count_all_histories()
    
    # 转换为响应模型并设置 image_name
    response_histories = []
    for h in histories:
        resp = ProcessHistoryResponse.model_validate(h)
        if hasattr(h, 'image') and h.image:
            resp.image_name = h.image.original_filename
        response_histories.append(resp)
    
    return ProcessHistoryListResponse(total=total, histories=response_histories)