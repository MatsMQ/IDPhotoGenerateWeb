from celery import Celery
import os
import sys

# 添加 src 目录到 Python 路径
src_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, src_dir)

# 创建 Celery 实例
celery_app = Celery(
    'tasks',
    broker='redis://localhost:6379/0',
    backend='redis://localhost:6379/0'
)

# 配置
celery_app.conf.update(
    task_serializer='json',
    accept_content=['json'],
    result_serializer='json',
    timezone='Asia/Shanghai',
    enable_utc=True,
    # # 任务队列配置（使用正确的格式）
    # task_routes = {
    #     'tasks.image_tasks.process_image': {'queue': 'image_processing'},
    #     'tasks.image_tasks.batch_process_images': {'queue': 'batch_processing'},
    # }
    # 使用 imports 配置让 Celery 自动加载任务模块
    imports=('tasks.image_tasks',)
)

# 显式导入任务而不是依赖 autodiscover
# import tasks.image_tasks

# # 或者手动注册（作为备用方案）
# celery_app.register_task(tasks.image_tasks.process_image)
# celery_app.register_task(tasks.image_tasks.batch_process_images)

# print("Registered tasks:")
# print("  - tasks.image_tasks.process_image")
# print("  - tasks.image_tasks.batch_process_images")

# 自动发现任务
# celery_app.autodiscover_tasks(['tasks'])

