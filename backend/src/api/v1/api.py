from fastapi import APIRouter
from api.v1.endpoints import users, auth, images, history

api_router = APIRouter()
api_router.include_router(users.router, prefix="/users", tags=["users"])
api_router.include_router(auth.router, prefix="/auth", tags=["auth"])
api_router.include_router(images.router, prefix="/images", tags=["images"])
api_router.include_router(history.router, prefix="/history", tags=["history"])
