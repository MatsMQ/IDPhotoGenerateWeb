import os
import sys

# 添加当前目录到 Python 路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from core.celery_config import celery_app

if __name__ == '__main__':
    print("Starting Celery worker...")
    print("Make sure Redis is running on localhost:6379")
    print("\nYou can also start worker from command line:")
    print("cd src && celery -A core.celery_config worker --loglevel=info --pool=solo")