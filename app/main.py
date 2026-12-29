from fastapi import FastAPI, logger

from fastapi.middleware.cors import CORSMiddleware

import logging


logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    handlers=[logging.StreamHandler()],
)
logger = logging.getLogger("fastapi_app")




app = FastAPI(title="VigilanciaForm API", description="API for VigilanciaForm project", version="1.0.0",
            )



@app.get("/health", tags=["Health Check"], summary="Verificar estado da API")
async def health_check():
    logger.info("Requisição recebida no endpoint /health")
    return {
        "status": "healthy",
        "message": "Servidor operando normalmente 🚀",
        "version": "1.0.0",
    }



# Adiciona o middleware de CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "https://odontosmartfrontend-production.up.railway.app"],   # ← exato, sem "*"
    allow_credentials=True,                    # ← agora funciona de verdade
    allow_methods=["*"],
    allow_headers=["*"],
)


# Evento opcional para logar quando a aplicação iniciar
@app.on_event("startup")
async def startup_event():
    logger.info("Aplicação FastAPI iniciada com sucesso e pronta para receber requisições.")





#INCLUINDO AS ROTAS DOS MÓDULOS
from app.api.v1.router import api_router
app.include_router(api_router, prefix="/api/v1")




from fastapi.staticfiles import StaticFiles

# Arquivos de imagem
app.mount(
    "/uploads",
    StaticFiles(directory="storage"),
    name="uploads"
)



if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)





# Arquivos de imagem
app.mount(
    "/uploads",
    StaticFiles(directory="storage"),
    name="uploads"
)
