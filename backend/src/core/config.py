import os
from pydantic_settings import BaseSettings

current_file = os.path.abspath(__file__)
project_root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(current_file))))
env_file_path = os.path.join(project_root, "backend", ".env")
upload_dir = os.path.join(project_root, "backend", "src", "uploads")
processed_dir = os.path.join(project_root, "backend", "src", "processed")

class Settings(BaseSettings):
    PROJECT_NAME: str = "图一乐项目"
    DATABASE_URL: str
    SECRET_KEY: str

    # 数据库详细配置
    DB_HOST: str = "127.0.0.1"
    DB_PORT: int = 3306
    DB_USER: str = "root"
    DB_PASSWORD: str = ""
    DB_DATABASE: str = "fastapi"

    # 邮件配置
    SMTP_HOST: str = "smtp.qq.com"
    SMTP_PORT: int = 587
    SMTP_USER: str | None = None
    SMTP_PASSWORD: str | None = None
    SMTP_FROM: str | None = None
    SMTP_USE_TLS: bool = True
    
    # 前端地址（用于构建验证链接）
    FRONTEND_URL: str = "http://localhost:3000"

    # HivisionIDPhotos API 配置
    HIVISION_API_URL: str = "http://localhost:8080" # HivisionIDPhotos API 地址
    HIVISION_ID_PHOTO_HEIGHT: int = 413
    HIVISION_ID_PHOTO_WIDTH: int = 295

    model_config = {
        "env_file": env_file_path
    }


settings = Settings()

config = {
    'connections': {
        'default': {
            'engine': 'tortoise.backends.mysql',
            'credentials': {
                'host': settings.DB_HOST,
                'port': settings.DB_PORT,
                'user': settings.DB_USER,
                'password': settings.DB_PASSWORD,
                'database': settings.DB_DATABASE,
                'minsize': 1,
                'maxsize': 5,
                'charset': 'utf8mb4',
                'echo': True
            }
        }
    },
    'apps': {
        'models': {
            'models': ['models', "aerich.models"],
            'default_connection': 'default'
        }
    },
    'use_tz': False,
    'timezone': 'Asia/Shanghai'
}