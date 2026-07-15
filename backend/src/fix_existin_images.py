import os
import sys
import asyncio

# 添加 src 目录到 Python 路径
src_dir = os.path.dirname(os.path.abspath(__file__))
if src_dir not in sys.path:
    sys.path.insert(0, src_dir)

from tortoise import Tortoise
from core.config import config
from models.image import Image, ImageStatus

async def fix_existing_images():
    print("正在初始化数据库连接...")
    await Tortoise.init(config=config)
    await Tortoise.generate_schemas()
    
    try:
        print("正在查找所有状态为 completed 但缺少处理后字段的图片...")
        images = await Image.filter(status=ImageStatus.COMPLETED)
        
        fixed_count = 0
        for image in images:
            # 检查是否缺少必要的处理后字段
            if not image.processed_filename or not image.processed_file_path:
                print(f"正在修复图片: {image.original_filename} (ID: {image.id})")
                
                # 设置处理后字段
                name, ext = os.path.splitext(image.original_filename)
                image.processed_filename = f"{name}_processed.png"
                image.processed_file_path = image.file_path  # 暂时用原图路径
                image.processed_file_size = image.file_size
                image.processed_width = image.width
                image.processed_height = image.height
                
                await image.save()
                fixed_count += 1
        
        print(f"修复完成！共修复了 {fixed_count} 张图片")
        
    finally:
        await Tortoise.close_connections()

if __name__ == '__main__':
    asyncio.run(fix_existing_images())