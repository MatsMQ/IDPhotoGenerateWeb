import uvicorn
from fastapi import FastAPI
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from tortoise.contrib.fastapi import register_tortoise
from fastapi.middleware.cors import CORSMiddleware
# from apps.img_process import img_process as app1
# from apps.account_sys import account as app2
from api.v1.api import api_router
from core.config import config
from core.celery_config import celery_app

app = FastAPI()
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"]
)
# app.mount("/static", StaticFiles(directory="static"), name="static")

app.include_router(api_router, prefix="/api/v1")
# app.include_router(app1, prefix="/app01", tags=["图像处理"])
# app.include_router(app2, prefix="/app02", tags=["用户系统"])

register_tortoise(
    app=app,
    config=config,
    generate_schemas=True,  # 自动创建数据库表
    add_exception_handlers=True,  # 添加异常处理
)


@app.get("/")
async def index():
    return FileResponse("test.html")

if __name__ == '__main__':
    uvicorn.run(app, host="127.0.0.1", port=8000)
