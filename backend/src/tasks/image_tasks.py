import os
import sys
import asyncio
import base64
import requests
from io import BytesIO

# 添加 src 目录到 Python 路径
if __name__ == '__main__':
    src_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    if src_dir not in sys.path:
        sys.path.insert(0, src_dir)

# from celery import shared_task
from core.celery_config import celery_app
import time
from PIL import Image as PILImage
from tortoise import Tortoise
from core.config import config, processed_dir, settings
from models.image import Image, ImageStatus

# 确保处理后的目录存在
os.makedirs(processed_dir, exist_ok=True)

def call_hivision_api(image_path, height=413, width=295):
    """调用 HivisionIDPhotos API 处理图片"""
    api_url = f"{settings.HIVISION_API_URL}/idphoto"
    
    with open(image_path, 'rb') as f:
        files = {'input_image': f}
        data = {
            'height': height,
            'width': width,
            'hd': True,
            'dpi': 300
        }
        
        response = requests.post(api_url, files=files, data=data)
        response.raise_for_status()
        
        result = response.json()
        if not result.get('status'):
            raise Exception("Hivision API 处理失败")
        
        return result

def save_processed_image(base64_data, user_id, original_filename):
    """保存处理后的图片"""
    # 处理可能包含 data URL 前缀的 base64 数据
    if ',' in base64_data:
        base64_data = base64_data.split(',', 1)[1]
    # 解码 base64 数据
    image_data = base64.b64decode(base64_data)
    
    # 创建用户目录
    user_processed_dir = os.path.join(processed_dir, f"user_{user_id}")
    os.makedirs(user_processed_dir, exist_ok=True)
    
    # 生成文件名
    name, ext = os.path.splitext(original_filename)
    processed_filename = f"{name}_processed.png"
    processed_file_path = os.path.join(user_processed_dir, processed_filename)
    
    # 保存图片
    with open(processed_file_path, 'wb') as f:
        f.write(image_data)
    
    # 获取图片尺寸
    with PILImage.open(processed_file_path) as img:
        width, height = img.size
    
    return {
        'filename': processed_filename,
        'path': processed_file_path,
        'size': len(image_data),
        'width': width,
        'height': height
    }

# ========== 提取的公共图像处理函数 ==========
def process_single_image(image_id):
    """处理单个图像的核心逻辑（普通函数，非 Celery task）"""
    try:
        async def async_process():
            # 初始化数据库连接
            await Tortoise.init(config=config)
            await Tortoise.generate_schemas()
            
            try:
                # 获取图像
                image = await Image.get(id=image_id)
                
                # 更新状态为处理中
                image.status = ImageStatus.PROCESSING
                await image.save()
                
                # 调用 Hivision API 处理图像
                hivision_result = call_hivision_api(image.file_path)
                print("=\n" * 50)
                print("Hivision API 返回结果:")
                print(hivision_result)
                print("=\n" * 50)
                
                # 保存处理后的图片
                processed_info = save_processed_image(
                    hivision_result['image_base64_hd'],
                    image.user_id,
                    image.original_filename
                )
                
                # 更新状态为完成
                image.status = ImageStatus.COMPLETED
                image.processed_filename = processed_info['filename']
                image.processed_file_path = processed_info['path']
                image.processed_file_size = processed_info['size']
                image.processed_width = processed_info['width']
                image.processed_height = processed_info['height']
                await image.save()
                
                return {
                    "status": "completed", 
                    "image_id": image_id
                }
            finally:
                # 关闭数据库连接
                await Tortoise.close_connections()
        
        return asyncio.run(async_process())
        
    except Exception as e:
        async def async_error_handling():
            # 初始化数据库连接
            await Tortoise.init(config=config)
            await Tortoise.generate_schemas()
            
            try:
                image = await Image.get(id=image_id)
                image.status = ImageStatus.FAILED
                await image.save()
            except:
                pass
            finally:
                # 关闭数据库连接
                await Tortoise.close_connections()
        
        try:
            asyncio.run(async_error_handling())
        except:
            pass
        
        return {
            "status": "failed", 
            "error": str(e), 
            "image_id": image_id
        }

@celery_app.task(bind=True, name='tasks.image_tasks.process_image')
def process_image(self, image_id):
    """处理单个图像的 Celery task"""
    return process_single_image(image_id)

@celery_app.task(bind=True, name='tasks.image_tasks.batch_process_images')
def batch_process_images(self, image_ids):
    """批量处理多个图像的 Celery task"""
    results = []
    
    for i, image_id in enumerate(image_ids):
        try:
            # 更新任务进度
            self.update_state(
                state='PROGRESS',
                meta={
                    'current': i + 1,
                    'total': len(image_ids),
                    'status': f'处理中 ({i+1}/{len(image_ids)})'
                }
            )
            
            result = process_single_image(image_id)
            results.append(result)
            
        except Exception as e:
            results.append({
                "status": "failed", 
                "error": str(e), 
                "image_id": image_id
            })
    
    return {
        "batch_status": "completed",
        "total_images": len(image_ids),
        "successful": len([r for r in results if r.get('status') == 'completed']),
        "failed": len([r for r in results if r.get('status') == 'failed']),
        "results": results
    }