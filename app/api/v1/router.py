from fastapi import APIRouter



from modules.users.router import router as user_router
from app.modules.auth.router import router as auth_router

from app.modules.imagens.router import router as imagens_router

api_router = APIRouter()


api_router.include_router(user_router)

api_router.include_router(auth_router)






api_router.include_router(imagens_router)
